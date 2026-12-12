"""Checks for the About page roster and the shorter home page summary."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import build


class OrganizationChecks(unittest.TestCase):
    def test_only_about_shows_names_and_optional_portraits(self):
        department = {'name': '示例部门', 'members': [
            {'name': '甲', 'avatar': 'one.webp'},
            {'name': '乙 & 丙'},
        ]}
        summary = build.org_card(department)
        self.assertIn('2 人', summary)
        self.assertIn('class="department-heading"', summary)
        self.assertIn('<h3>示例部门</h3>', summary)
        self.assertNotIn('member-list', summary)
        self.assertNotIn('甲', summary)
        self.assertNotIn('<img', summary)

        detail = build.org_card(department, show_members=True)
        self.assertEqual(detail.count('<li>'), 2)
        self.assertEqual(detail.count('<img'), 1)
        self.assertIn('../assets/img/members/one.webp', detail)
        self.assertLess(detail.index('甲'), detail.index('乙 &amp; 丙'))

    def test_validate_member_data(self):
        site = dict.fromkeys(['name', 'nameFull', 'description'], 'Example')
        for member, valid in [
            ({'name': '甲'}, True),
            ({'name': '  '}, False),
            ({'name': '乙', 'avatar': 'missing-portrait.webp'}, False),
            ({'name': '丙', 'avatar': '../outside.png'}, False),
        ]:
            with self.subTest(member=member):
                org = {'items': [{'name': '示例部门', 'members': [member]}]}
                problems = build.validate(site, {}, {}, {}, org, {}, [])
                self.assertEqual(not problems, valid)
