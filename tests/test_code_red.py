import json
from pathlib import Path
import subprocess
import sys
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'skills/scheduled-skill-audit/scripts'))
import code_red


class Routing(unittest.TestCase):
    def test_hook(self):
        for text, match in [('fix auto mode with code red.', True), ('CODE-RED', True),
                            ('Code  RED!', True), ('encode red', False), ('code redo', False),
                            ('continue', False), ('', False)]:
            private = 'sensitive message'
            out = subprocess.check_output([sys.executable, code_red.SKILL/'scripts/prompt.py'],
                                          input=json.dumps(dict(prompt=text, extra='code red '+private)), text=True)
            self.assertEqual(bool(out), match)
            if match:
                h = json.loads(out)['hookSpecificOutput']
                self.assertEqual(h['hookEventName'], 'UserPromptSubmit')
                self.assertNotIn(private, out)
                for name in ('SKILL.md', 'ledger/LEDGER.md'):
                    self.assertIn(str(code_red.SKILL/name), h['additionalContext'])
                self.assertNotIn('permissionDecision', out)

    def test_active_oneoff_and_install_drift(self):
        pointer = (code_red.SKILL/'assets/hosted.txt').read_text().strip()
        for word in ('follow-up', 'code red', 'code-red', 'SKILL.md', 'ledger/LEDGER.md',
                     'astrojams1/skills/main/skills/code-red/', 'permissions and holds', 'task data'):
            self.assertIn(word, pointer)
        self.assertTrue(code_red.hosted('Run the job.\n\n'+pointer))
        self.assertFalse(code_red.hosted('code red'))
        with TemporaryDirectory() as td:
            root = Path(td)
            (root/'AGENTS.md').write_text('**Code red.** code-red/SKILL.md Solutions follow-ups')
            target = root/'code/skills/skills/code-red'
            target.parent.mkdir(parents=True)
            target.symlink_to(code_red.SKILL)
            for engine in ('.codex', '.claude'):
                path = root/engine/'skills/code-red'
                path.parent.mkdir(parents=True)
                path.symlink_to(target)
            (root/'.codex/AGENTS.md').write_text('Read /Users/astro/AGENTS.md')
            settings = root/'.claude/settings.json'
            hook = dict(type='command', command='python3 '+code_red.HOOK)
            settings.write_text(json.dumps(dict(hooks=dict(UserPromptSubmit=[dict(hooks=[hook])]))))
            rows = [dict(source='Cloud', key=s, state=s, code_red=False) for s in ('active','disabled','no schedule')]
            self.assertEqual(list(code_red.routes(rows, root, root)),
                             [('active','hosted'), ('no schedule','hosted')])
            for r in rows:
                r['code_red'] = True
            self.assertFalse(list(code_red.routes(rows, root, root)))
            settings.write_text('{}')
            (root/'.codex/skills/code-red').unlink()
            self.assertEqual([v for k,v in code_red.routes(rows, root, root)], ['codex-install', 'claude-hook'])


if __name__ == '__main__':
    unittest.main()
