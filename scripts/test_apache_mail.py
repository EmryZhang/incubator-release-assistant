# SPDX-License-Identifier: Apache-2.0
"""Mail format regressions; no network or sending."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from check_apache_mail import MailError, build, check_request, verify, reply_parent

BODY = ('Hi all,\n\nPlease review this candidate.\nThe files are available for review.\n\n'
        '[ ] +1 approve\n[ ]  0 no opinion\n[ ] -1 disapprove (please explain)\n\nThanks,\nYanrui Zhang\n')
DRAFT = ('From: Yanrui Zhang <rm@example.org>\nTo: dev@example.org\n'
         'Reply-To: dev@example.org\nSubject: [VOTE] Example 1.0 RC1\n\n' + BODY)


def evidence(request):
    payload = copy.deepcopy(request['payload'])
    payload['headers'] = [{'name': k, 'value': v} for k, v in {
        'From': request['from_address'], 'To': request['to'], 'Reply-To': request['reply_to'],
        'Subject': request['subject'], 'Message-ID': '<vote@example.org>',
        'Content-Type': 'text/plain; charset="UTF-8"'}.items()]
    sent = {'label_ids': ['SENT'], 'payload': payload}
    archive = {'message-id': '<vote@example.org>', 'subject': request['subject'], 'body': BODY}
    return sent, archive


class MailRegression(unittest.TestCase):
    def setUp(self):
        self.request = build(DRAFT, 'Yanrui Zhang')
        self.sent, self.archive = evidence(self.request)

    def verify(self):
        return verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang')

    def test_plain_vote_passes(self):
        self.assertEqual(self.verify(), BODY)

    def test_html_only_blocked(self):
        self.request['payload']['mime_type'] = 'text/html'
        with self.assertRaisesRegex(MailError, 'text/plain'):
            check_request(self.request, DRAFT)

    def test_old_rc2_alternative_blocked(self):
        self.request['payload'] = {'mime_type': 'multipart/alternative', 'parts': [
            self.request['payload'], {'mime_type': 'text/html', 'body': {
                'content': '<div style="white-space:pre-wrap">' + BODY + '</div>'}}]}
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_nested_html_part_blocked(self):
        self.request['payload']['parts'] = [{'mime_type': 'text/html'}]
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_missing_utf8_blocked(self):
        del self.request['payload']['charset']
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_body_mutation_after_review_blocked(self):
        self.request['payload']['body']['content'] += 'Extra text\n'
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_unreviewed_recipient_blocked(self):
        self.request['bcc'] = 'other@example.org'
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_raw_mime_bypass_blocked(self):
        self.request['raw'] = 'unreviewed MIME'
        with self.assertRaises(MailError):
            check_request(self.request, DRAFT)

    def test_html_markup_in_plain_draft_blocked(self):
        with self.assertRaises(MailError):
            build(DRAFT.replace('Hi all,', '<div>Hi all,</div>'))

    def test_collapsed_ballot_blocked_before_send(self):
        with self.assertRaises(MailError):
            build(DRAFT.replace('\n[ ]', ' [ ]'))

    def test_missing_ballot_blocked(self):
        with self.assertRaises(MailError):
            build(DRAFT.replace('[ ]  0 no opinion\n', ''))

    def test_duplicate_draft_header_blocked(self):
        with self.assertRaises(MailError):
            build('To: hidden@example.org\n' + DRAFT)

    def test_sent_html_even_if_plain_draft_blocked(self):
        self.sent['payload']['mime_type'] = 'multipart/alternative'
        with self.assertRaises(MailError):
            self.verify()

    def test_sent_missing_charset_blocked(self):
        self.sent['payload']['headers'][-1]['value'] = 'text/plain'
        with self.assertRaises(MailError):
            self.verify()

    def test_archive_rc3_full_whitespace_collapse_blocked(self):
        self.archive['body'] = ' '.join(BODY.split())
        with self.assertRaises(MailError):
            self.verify()

    def test_one_missing_blank_line_blocked(self):
        self.archive['body'] = BODY.replace('Hi all,\n\n', 'Hi all,\n')
        with self.assertRaisesRegex(MailError, 'paragraph'):
            self.verify()

    def test_ballot_merge_with_other_paragraphs_intact_blocked(self):
        self.archive['body'] = BODY.replace('\n[ ]', ' [ ]')
        with self.assertRaisesRegex(MailError, 'merged'):
            self.verify()

    def test_signature_merge_blocked(self):
        self.archive['body'] = BODY.replace('Thanks,\nYanrui', 'Thanks, Yanrui')
        with self.assertRaisesRegex(MailError, 'Signature'):
            self.verify()

    def test_soft_wrap_inside_paragraph_allowed(self):
        self.archive['body'] = BODY.replace('candidate.\nThe files', 'candidate. The files')
        self.verify()

    def test_crlf_allowed(self):
        self.archive['body'] = BODY.replace('\n', '\r\n')
        self.verify()

    def test_wrong_message_id_blocked(self):
        self.archive['message-id'] = '<different@example.org>'
        with self.assertRaises(MailError):
            self.verify()

    def test_failed_readback_not_success(self):
        self.sent = {'isError': True}
        with self.assertRaises(MailError):
            self.verify()

    def test_cli_failure_is_nonzero_and_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'draft.txt').write_text(DRAFT, encoding='utf-8')
            self.request['payload']['mime_type'] = 'text/html'
            (root / 'request.json').write_text(json.dumps(self.request), encoding='utf-8')
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('check_apache_mail.py')),
                'check', '--draft', str(root / 'draft.txt'), '--request', str(root / 'request.json'),
                '--signature', 'Yanrui Zhang', '--report', str(root / 'report.json')], capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(json.loads((root / 'report.json').read_text())['passed'])

    def reply_fixture(self):
        parent = copy.deepcopy(self.sent)
        parent.update(id='parent-id', thread_id='parent-thread')
        parent['payload']['headers'].append({'name': 'Date', 'value': 'Tue, 20 Oct 2026 12:16:25 -0400'})
        self.request['reply_message_id'] = 'parent-id'
        self.sent['thread_id'] = 'parent-thread'
        self.sent['payload']['headers'].extend([
            {'name': 'In-Reply-To', 'value': '<vote@example.org>'},
            {'name': 'References', 'value': '<vote@example.org>'}])
        quote = reply_parent(self.request, parent)[2]
        self.sent['payload']['body']['content'] = BODY + quote
        self.archive['body'] = BODY + quote
        self.archive['in-reply-to'] = '<vote@example.org>'
        return parent

    def test_exact_automatic_parent_quote_allowed(self):
        parent = self.reply_fixture()
        verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def test_quote_cannot_bypass_missing_parent(self):
        self.reply_fixture()
        with self.assertRaisesRegex(MailError, 'parent MIME'):
            self.verify()

    def test_changed_quote_rejected(self):
        parent = self.reply_fixture()
        self.sent['payload']['body']['content'] += '\n> Invented parent text'
        with self.assertRaisesRegex(MailError, 'exact verified-parent'):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def test_wrong_parent_message_id_rejected(self):
        parent = self.reply_fixture()
        parent['id'] = 'other-message'
        with self.assertRaisesRegex(MailError, 'target differs'):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def test_wrong_reply_thread_rejected(self):
        parent = self.reply_fixture()
        self.sent['thread_id'] = 'other-thread'
        with self.assertRaisesRegex(MailError, 'thread differs'):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def test_wrong_references_rejected(self):
        parent = self.reply_fixture()
        self.sent['payload']['headers'][-1]['value'] = '<different@example.org>'
        with self.assertRaisesRegex(MailError, 'References'):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def test_reply_archive_collapse_still_rejected(self):
        parent = self.reply_fixture()
        self.archive['body'] = ' '.join(self.archive['body'].split())
        with self.assertRaises(MailError):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent)

    def add_list_footer(self):
        self.archive['list'] = '<dev.example.org>'
        self.archive['body'] += ('\n\n' + '-' * 69 + '\nTo unsubscribe, e-mail: dev-unsubscribe@example.org'
                                 '\nFor additional commands, e-mail: dev-help@example.org\n\n')

    def test_exact_list_manager_footer_allowed(self):
        self.add_list_footer()
        self.verify()

    def test_unexpected_content_after_footer_rejected(self):
        self.add_list_footer()
        self.archive['body'] += 'Unexpected extra message'
        with self.assertRaises(MailError):
            self.verify()

    def test_wrong_list_footer_rejected(self):
        self.add_list_footer()
        self.archive['body'] = self.archive['body'].replace('dev-help@example.org', 'other-help@example.org')
        with self.assertRaises(MailError):
            self.verify()

    def test_missing_paragraph_with_footer_still_rejected(self):
        self.add_list_footer()
        self.archive['body'] = self.archive['body'].replace('Hi all,\n\n', 'Hi all,\n')
        with self.assertRaises(MailError):
            self.verify()

    def test_parent_quote_public_sender_redaction_allowed(self):
        parent = self.reply_fixture()
        public = {'message-id': '<vote@example.org>', 'from': 'Yanrui Zhang <rm...@example.org>'}
        self.archive['body'] = self.archive['body'].replace('Yanrui Zhang <rm@example.org> wrote:',
                                                          public['from'] + ' wrote:')
        verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent, public)

    def test_unverified_public_parent_redaction_rejected(self):
        parent = self.reply_fixture()
        public = {'message-id': '<other@example.org>', 'from': 'Yanrui Zhang <rm...@example.org>'}
        with self.assertRaisesRegex(MailError, 'Public parent Message-ID'):
            verify(self.request, DRAFT, self.sent, self.archive, 'Yanrui Zhang', parent, public)


if __name__ == '__main__':
    unittest.main()
