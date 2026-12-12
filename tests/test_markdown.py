"""Regression checks for inline Markdown in articles and the operations manual."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import build


class MarkdownChecks(unittest.TestCase):
    def test_relative_links_open_in_same_tab(self):
        html = build.render_md('到[投稿页](../../contribute/index.html)或[加入我们](../../join/index.html)')
        self.assertIn('<a href="../../contribute/index.html">投稿页</a>', html)
        self.assertIn('<a href="../../join/index.html">加入我们</a>', html)

    def test_external_link_escaping_and_protocols(self):
        html = build.md_inline('[课程](https://example.org/?x=1&y=2)')
        self.assertIn('href="https://example.org/?x=1&amp;y=2"', html)
        self.assertIn('target="_blank" rel="noopener noreferrer"', html)
        for target in ('javascript:alert', 'data:text/html,abc', '//example.org', r'..\bad'):
            with self.subTest(target=target):
                self.assertNotIn('<a ', build.md_inline(f'[链接]({target})'))

    def test_emphasis_across_soft_line_breaks(self):
        html = build.render_md('**传统单一模型\n智能体**\n\n> **第一行\n> 第二行**')
        self.assertIn('<p><strong>传统单一模型 智能体</strong></p>', html)
        self.assertIn('<blockquote><strong>第一行 第二行</strong></blockquote>', html)

    def test_list_continuations_stay_in_their_items(self):
        for tag, prefix in [('ul', '-'), ('ol', '1.')]:
            html = build.render_md(f'{prefix} **学院 `icse`\n  HTTP 412**\n{prefix} 下一条')
            self.assertEqual(html, f'<{tag}><li><strong>学院 <code>icse</code> HTTP 412</strong>'
                                   f'</li><li>下一条</li></{tag}>')

    def test_manual_examples_remain_literal(self):
        html = build.md_inline('`**加粗**`、`[文字](../join/index.html)`、`<标签>`')
        self.assertEqual(html, '<code>**加粗**</code>、<code>[文字](../join/index.html)</code>'
                               '、<code>&lt;标签&gt;</code>')
