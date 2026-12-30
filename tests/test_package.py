"""Package regression checks; no fake agent runtime or provider APIs."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_package', ROOT / 'scripts/check_package.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='nightcrawler-package-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'skills/example').mkdir(parents=True)
        self.skill = self.root / 'skills/example/SKILL.md'
        self.skill.write_text('---\nname: example\ndescription: "Example workflow."\n---\n# Example\n')
        for folder in ('.claude-plugin', '.codex-plugin'):
            (self.root / folder).mkdir()
            (self.root / folder / 'plugin.json').write_text(json.dumps(
                {'name': 'fixture', 'version': '1.0.0', 'skills': './skills/'}))

    def test_real_package_and_minimal_fixture(self):
        self.assertEqual(package.check(ROOT), [])
        self.assertEqual(package.check(self.root), [])

    def test_missing_referenced_resource_is_reported(self):
        self.skill.write_text(self.skill.read_text() + '\n[Guide](missing.md)\n')
        self.assertTrue(any('broken local link' in error for error in package.check(self.root)))

    def test_missing_section_in_a_linked_file_is_reported(self):
        guide = self.skill.parent / 'guide.md'
        guide.write_text('# Guide\n\n## Running checks, or the app\n')
        original = self.skill.read_text()
        self.skill.write_text(original + '\n[Guide](guide.md#running-checks-or-the-app)\n')
        self.assertEqual(package.check(self.root), [])
        self.skill.write_text(original + '\n[Guide](guide.md#gone)\n')
        self.assertTrue(any('broken local anchor' in error for error in package.check(self.root)))

    def test_shared_document_no_skill_links_to_is_reported(self):
        guide = self.root / 'shared/guides/data.md'
        guide.parent.mkdir(parents=True)
        guide.write_text('# Data\n')
        self.assertTrue(any('not linked from any skill' in error for error in package.check(self.root)))
        self.skill.write_text(self.skill.read_text() + '\n[Data](../../shared/guides/data.md)\n')
        self.assertEqual(package.check(self.root), [])

    def test_code_examples_are_not_treated_as_links(self):
        self.skill.write_text(self.skill.read_text() + '\n```markdown\n[Example](not-a-file.md)\n```\n')
        self.assertEqual(package.check(self.root), [])

    def test_wrong_skill_identity_is_reported(self):
        self.skill.write_text(self.skill.read_text().replace('name: example', 'name: other'))
        self.assertTrue(any('name differs' in error for error in package.check(self.root)))

    def test_unexposed_skills_and_version_drift_are_reported(self):
        (self.root / 'empty').mkdir()
        path = self.root / '.codex-plugin/plugin.json'
        path.write_text(json.dumps({'name': 'fixture', 'version': '2.0.0', 'skills': './empty/'}))
        errors = package.check(self.root)
        self.assertTrue(any('not exposed' in error for error in errors))
        self.assertTrue(any('disagree on version' in error for error in errors))

    def test_malformed_manifest_is_reported(self):
        (self.root / '.codex-plugin/plugin.json').write_text('{')
        self.assertTrue(any('.codex-plugin/plugin.json:' in error for error in package.check(self.root)))


if __name__ == '__main__':
    unittest.main()
