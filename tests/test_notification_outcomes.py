import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/scheduled-skill-audit/scripts'))
import notifications as n


class TestNotificationOutcomes(unittest.TestCase):
    def test_result_buried_in_summary(self):
        text = '<routine_summary>\nThe shop asked about the front. We said yes and sent photos.\n</routine_summary>'
        self.assertEqual(n.first_sentence(text), 'The shop asked about the front.')
        self.assertEqual(n.preview_issue(text), 'request without outcome')
        self.assertTrue(n.preview_issue('**New question from a partner**\nConfirmed the date.'))
        self.assertTrue(n.preview_issue('We replied. The service is included.'))

    def test_standalone_outcome_or_real_hold(self):
        for text in ('We told the shop both sides are covered and sent photos.',
                     'No reply sent. The sender failed and needs a sign-in.',
                     'We sent the quote they requested.',
                     'The draft is unsent while we check the dates.',
                     'The customer asked about hours and we confirmed Friday.',
                     'Sign: [agreement](https://example.org)',
                     'The site is live.'):
            self.assertIsNone(n.preview_issue(text), text)

    def test_multiple_turns_and_no_content_saved(self):
        calls = {'one': 'Private Company asked about service. I answered.',
                 'two': 'I sent the estimate.', 'three': '<routine_summary></routine_summary>'}
        summary = n.inspect_pushes(calls)
        self.assertEqual((summary['count'], summary['flagged']), (3, 2))
        self.assertNotIn('Private', str(summary))
        self.assertEqual(n.inspect_pushes({})['count'], 0)


if __name__ == '__main__':
    unittest.main()
