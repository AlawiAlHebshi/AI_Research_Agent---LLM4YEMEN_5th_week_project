"""Offline report labels follow answer text, without translating its evidence."""

from types import SimpleNamespace
import unittest

from main import ResearchResponse, format_report
from report_language import text_language


class ReportLanguageTests(unittest.TestCase):
    def test_mixed_text_and_neutral_fallback(self):
        self.assertEqual(text_language("ML لتحسين الزراعة وتحليل المحاصيل والتربة"), "ar")
        self.assertEqual(text_language("Machine learning improves agricultural outcomes."), "en")
        self.assertEqual(text_language("123 [1]", fallback="ar"), "ar")
        self.assertEqual(text_language("", fallback="en"), "en")

    def test_report_labels_follow_summary_and_preserve_sources_and_content(self):
        cases = [
            ("English topic", "استخدام التعلم الآلي لتحسين المحاصيل الزراعية.", ("الموضوع", "المصادر", "الأدوات المستخدمة")),
            ("عنوان عربي", "Machine learning can improve agricultural outcomes.", ("Topic", "Sources", "Tools used")),
        ]
        for topic, summary, labels in cases:
            with self.subTest(summary=summary):
                response = ResearchResponse(topic=topic, summary=summary,
                    sources=["https://example.org/paper"], tools_used=["search_openalex"])
                report = format_report(response)
                self.assertTrue(report.startswith(f"{labels[0]}: {topic}\n\n{summary}"))
                self.assertIn(f"\n\n{labels[1]}:\n1. https://example.org/paper", report)
                self.assertTrue(report.endswith(f"{labels[2]}: search_openalex"))

    def test_missing_bibliographic_fields_follow_report_language(self):
        paper = SimpleNamespace(title="Original paper title", authors=[], year=None, publication_type="article")
        context = SimpleNamespace(papers={"https://example.org/paper": paper})
        for summary, author, year in [
            ("Evidence from agricultural studies.", "Author unavailable", "Year unavailable"),
            ("أدلة مسترجعة من دراسات زراعية متعددة.", "المؤلف غير متاح", "السنة غير متاحة"),
        ]:
            with self.subTest(summary=summary):
                response = ResearchResponse(topic="Topic", summary=summary,
                    sources=["https://example.org/paper"], tools_used=[])
                report = format_report(response, context)
                self.assertIn(f"Original paper title — {author} ({year})", report)
                self.assertIn("https://example.org/paper", report)
