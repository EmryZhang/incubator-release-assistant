# SPDX-License-Identifier: Apache-2.0
"""Offline Apache mail gate. Never sends mail; nonzero exit means STOP."""
import argparse
from datetime import datetime, timezone
from email import policy
from email.parser import Parser
from email.utils import getaddresses
import hashlib
import json
from pathlib import Path
import re


class MailError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise MailError(message)


def lf(text):
    require(isinstance(text, str), 'Missing decoded text body')
    return text.replace('\r\n', '\n')


def layout(body, subject='', signature=''):
    body = lf(body)
    require(not re.search(r'[\x00-\x08\x0b-\x1f\x7f]', body), 'Control character in body')
    require(not re.search(r'</?(?:html|body|div|p|br|span|table|style|a)\b', body, re.I),
            'HTML markup is forbidden in Apache plain-text mail')
    require(len(body.strip().split('\n\n')) >= 2, 'Missing paragraph blank lines')
    if signature:
        require(signature in body.splitlines(), 'Signature must occupy its own line')
        require('\n\n' + signature in body or '\n\nThanks,\n' + signature in body,
                'Signature block must be separated from the message')
    ballot, positions = [], []
    for i, line in enumerate(body.splitlines()):
        if line.startswith('>'):
            continue
        markers = re.findall(r'\[ \]\s*([+-]1|0)\b', line)
        require(len(markers) <= 1, 'Ballot options merged onto one line')
        if markers:
            require(re.fullmatch(r'\[ \]\s*([+-]1|0)\s+[^\n]+', line) is not None,
                    'Ballot option must occupy its own line')
            ballot.extend(markers)
            positions.append(i)
    if subject.startswith('[VOTE]'):
        require(ballot == ['+1', '0', '-1'], 'Vote requires separate +1, 0 and -1 options')
        require(positions == list(range(positions[0], positions[0] + 3)),
                'Ballot options must be consecutive lines')
    return body


HEADER_FIELDS = {'From': 'from_address', 'To': 'to', 'Cc': 'cc', 'Bcc': 'bcc',
                 'Reply-To': 'reply_to', 'Subject': 'subject'}


def read_draft(text):
    text = lf(text)
    require('\n\n' in text, 'Draft needs headers and a blank line before body')
    head, body = text.split('\n\n', 1)
    parsed = Parser(policy=policy.default).parsestr(head + '\n\n')
    require(not parsed.defects, 'Malformed draft headers')
    allowed = {k.lower() for k in HEADER_FIELDS}
    require(all(k.lower() in allowed for k in parsed.keys()),
            'Draft contains an unsupported header; record threading separately')
    require(all(len(parsed.get_all(k, [])) <= 1 for k in HEADER_FIELDS), 'Duplicate draft header')
    fields = {v: str(parsed[k]) for k, v in HEADER_FIELDS.items() if parsed[k] is not None}
    require(all(fields.get(k) for k in ['from_address', 'to', 'subject']), 'Missing From/To/Subject')
    return fields, body


def build(draft, signature=''):
    fields, body = read_draft(draft)
    layout(body, fields['subject'], signature)
    return {**fields, 'payload': {'mime_type': 'text/plain', 'charset': 'UTF-8',
                                'body': {'content': body}}}


def plain_payload(payload, sent=False):
    require(isinstance(payload, dict), 'Missing MIME payload')
    require(payload.get('mime_type', '').lower() == 'text/plain',
            'Only a single text/plain MIME body is permitted; HTML/multipart blocked')
    require(not payload.get('parts'), 'MIME alternatives/attachments are blocked')
    if sent:
        headers = {h['name'].lower(): h['value'] for h in payload.get('headers', [])}
        charset = re.search(r'charset\s*=\s*["\']?([^\s;"\']+)',
                            headers.get('content-type', ''), re.I)
        require(charset is not None and charset[1].lower() == 'utf-8', 'Sent MIME must declare UTF-8')
    else:
        require(set(payload) <= {'mime_type', 'charset', 'body'}, 'Unsupported MIME field')
        require(payload.get('charset', '').lower() == 'utf-8', 'MIME must declare UTF-8')
        require(isinstance(payload.get('body'), dict) and set(payload['body']) == {'content'},
                'Only a decoded content body is permitted')
    return lf(payload.get('body', {}).get('content'))


def check_request(request, draft, signature=''):
    approved = build(draft, signature)
    require(isinstance(request, dict), 'Request must be an object')
    allowed = set(HEADER_FIELDS.values()) | {'payload', 'reply_message_id', 'thread_id', 'response_fields'}
    require(set(request) <= allowed, 'Unknown request field or raw MIME bypass')
    for key in HEADER_FIELDS.values():
        require(request.get(key, '') == approved.get(key, ''), 'Request header differs from reviewed draft: ' + key)
    body = plain_payload(request.get('payload'))
    require(body == approved['payload']['body']['content'], 'Request body differs from reviewed draft')
    layout(body, request['subject'], signature)
    return body


def unwrap(value):
    require(isinstance(value, dict) and not value.get('isError'), 'Readback failed')
    return value.get('structuredContent', value)


def paragraph_shape(body):
    # Ignore soft wrapping INSIDE each paragraph, never the paragraph boundaries.
    return [' '.join(block.split()) for block in lf(body).strip().split('\n\n')]


def reply_parent(request, parent):
    parent = unwrap(parent)
    require(parent.get('id') == request.get('reply_message_id'), 'Reply target differs from verified parent')
    payload = parent.get('payload', {})
    headers = {h['name'].lower(): h['value'] for h in payload.get('headers', [])}
    require(all(headers.get(k) for k in ['message-id', 'date', 'from']), 'Missing parent headers')
    if payload.get('mime_type') == 'text/plain':
        plain = payload
    else:
        parts = [p for p in payload.get('parts', []) if p.get('mime_type') == 'text/plain']
        require(len(parts) == 1, 'Parent needs one unambiguous decoded plain-text body')
        plain = parts[0]
    quote = ('\n\nOn ' + headers['date'] + ', ' + headers['from'] + ' wrote:\n' +
             '\n'.join('> ' + line for line in lf(plain.get('body', {}).get('content')).splitlines()))
    return parent, headers, quote


def archive_body(archive, request):
    body = lf(archive.get('body'))
    # Remove ONLY the exact list-manager footer for a reviewed recipient.
    for _, address in getaddresses([request['to']]):
        if '@' not in address:
            continue
        name, domain = address.split('@', 1)
        if archive.get('list') != '<' + name + '.' + domain + '>':
            continue
        footer = ('\n\n' + '-' * 69 + '\nTo unsubscribe, e-mail: ' + name + '-unsubscribe@' + domain +
                  '\nFor additional commands, e-mail: ' + name + '-help@' + domain + '\n\n')
        if body.endswith(footer):
            return body[:-len(footer)]
    return body


def verify(request, draft, sent, archive, signature='', parent=None, parent_archive=None):
    body = check_request(request, draft, signature)
    sent = unwrap(sent)
    require('SENT' in sent.get('label_ids', []), 'No SENT evidence')
    payload = sent.get('payload', {})
    sent_body = plain_payload(payload, sent=True)
    sent_headers = {h['name'].lower(): h['value'] for h in payload.get('headers', [])}
    if request.get('reply_message_id'):
        require(parent is not None, 'Reply verification requires the actual parent MIME')
        parent, parent_headers, quote = reply_parent(request, parent)
        require(sent.get('thread_id') == parent.get('thread_id') and bool(sent.get('thread_id')),
                'Sent Gmail thread differs from verified parent')
        require(sent_headers.get('in-reply-to') == parent_headers['message-id'], 'Sent parent header differs')
        require(sent_headers.get('references', '').split()[-1:] == [parent_headers['message-id']],
                'Sent References do not end with verified parent')
        require(sent_body in (body, body + quote),
                'Sent body differs; only an exact verified-parent quote may be appended')
    else:
        require(sent_body == body, 'Sent body differs from checked request')
    for header, key in HEADER_FIELDS.items():
        require(sent_headers.get(header.lower(), '') == request.get(key, ''), 'Sent header differs: ' + header)
    archive = unwrap(archive)
    archive = archive.get('thread', archive.get('email', archive))
    require(archive.get('message-id') == sent_headers.get('message-id') and bool(archive.get('message-id')),
            'Archive Message-ID differs or is missing')
    require(archive.get('subject') == request['subject'], 'Archive subject differs')
    public_expected = sent_body
    if parent_archive is not None:
        require(bool(request.get('reply_message_id')), 'Public parent supplied for a non-reply')
        public_parent = unwrap(parent_archive)
        public_parent = public_parent.get('thread', public_parent.get('email', public_parent))
        require(public_parent.get('message-id') == parent_headers['message-id'], 'Public parent Message-ID differs')
        require(bool(public_parent.get('from')), 'Public parent sender missing')
        if sent_body == body + quote:
            old_header = 'On ' + parent_headers['date'] + ', ' + parent_headers['from'] + ' wrote:\n'
            new_header = 'On ' + parent_headers['date'] + ', ' + public_parent['from'] + ' wrote:\n'
            public_expected = body + quote.replace(old_header, new_header, 1)
    archived_body = archive_body(archive, request)
    layout(archived_body, request['subject'], signature)
    require(paragraph_shape(archived_body) == paragraph_shape(public_expected),
            'Archive paragraph structure/content differs; normalized words are insufficient')
    require(archive.get('in-reply-to', '') == sent_headers.get('in-reply-to', ''), 'Archive parent differs')
    return body


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def save(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['build', 'check', 'verify'])
    parser.add_argument('--draft', required=True, help='Reviewed UTF-8 text with From/To/Subject headers')
    parser.add_argument('--signature', required=True, help='Expected signature on a separate line')
    parser.add_argument('--request')
    parser.add_argument('--sent')
    parser.add_argument('--archive')
    parser.add_argument('--parent', help='Reply verification: actual parent Gmail MIME, never a guessed quote')
    parser.add_argument('--parent-archive', help='Actual public parent for its redacted quote attribution only')
    parser.add_argument('--output', help='build only: new checked plain-text request; never overwrites')
    parser.add_argument('--report', required=True)
    args = parser.parse_args()
    report = {'utc': datetime.now(timezone.utc).isoformat(), 'mode': args.mode,
              'passed': False, 'mail_sent': False, 'send_authorization': False,
              'rendered_visual_check': 'not performed by this offline checker',
              'thread_tree_check': 'separate public thread-tree check still required'}
    try:
        require(bool(args.signature.strip()), 'Expected signature must not be empty')
        draft = Path(args.draft).read_text(encoding='utf-8-sig')
        if args.mode == 'build':
            require(bool(args.output), 'build requires --output')
            require(not Path(args.output).exists(), 'Will not overwrite an existing request')
            request = build(draft, args.signature)
            body = check_request(request, draft, args.signature)
            save(args.output, request)
        else:
            require(bool(args.request), 'check/verify requires --request')
            request = load(args.request)
            if args.mode == 'verify':
                require(bool(args.sent and args.archive), 'verify requires Sent MIME and archive readbacks')
                body = verify(request, draft, load(args.sent), load(args.archive), args.signature,
                              load(args.parent) if args.parent else None,
                              load(args.parent_archive) if args.parent_archive else None)
            else:
                body = check_request(request, draft, args.signature)
        report.update(passed=True, body_sha256=hashlib.sha256(body.encode('utf-8')).hexdigest(),
                      request_sha256=hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest())
    except (MailError, ValueError, TypeError, KeyError, OSError) as error:
        report['failure'] = str(error)
    save(args.report, report)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
