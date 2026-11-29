"""
Government Schemes Refactored Layout Verification Suite
Verifies:
1. Scheme cards visually and structurally match the reference layout (.ag-news-card).
2. Short summary (2-4 lines), important benefits & subsidy percentage highlight are displayed.
3. 'View Details ->' option is present at the bottom-right corner of each card.
4. Modal displays complete scheme information (description, benefits, eligibility, documents, process, portal link, helpline).
5. Agriculture News section remains completely untouched.
"""
import unittest
import os
import re
import sys

# Ensure UTF-8 output on Windows console
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class TestGovernmentSchemesRefactored(unittest.TestCase):

    def setUp(self):
        self.schemes_js_path = os.path.join(BASE_DIR, "js", "schemes.js")
        self.farmer_css_path = os.path.join(BASE_DIR, "css", "farmer.css")
        self.features_js_path = os.path.join(BASE_DIR, "js", "features-farmer.js")
        self.html_path = os.path.join(BASE_DIR, "dashboard-farmer.html")

        with open(self.schemes_js_path, "r", encoding="utf-8") as f:
            self.schemes_js = f.read()

        with open(self.farmer_css_path, "r", encoding="utf-8") as f:
            self.farmer_css = f.read()

        with open(self.features_js_path, "r", encoding="utf-8") as f:
            self.features_js = f.read()

        with open(self.html_path, "r", encoding="utf-8") as f:
            self.html = f.read()

    def test_scheme_card_structure_matches_reference(self):
        """Scheme cards must adopt the reference article.scheme-card.ag-news-card structure."""
        self.assertIn('<article class="scheme-card ag-news-card"', self.schemes_js)
        self.assertIn('<div class="ag-card-meta">', self.schemes_js)
        self.assertIn('<span class="ag-category">', self.schemes_js)
        self.assertIn('<span class="ag-verified">', self.schemes_js)
        self.assertIn('<h3 class="scheme-card-title">', self.schemes_js)
        self.assertIn('class="ag-highlight-pill price"', self.schemes_js)
        self.assertIn('<p class="ag-clamp scheme-card-summary">', self.schemes_js)
        self.assertIn('<footer>', self.schemes_js)

    def test_view_details_button_bottom_right(self):
        """Cards must feature 'View Details' with right arrow icon at the bottom-right of the card footer."""
        self.assertIn('scheme-btn-view-details', self.schemes_js)
        self.assertIn('View Details <i class="fa-solid fa-arrow-right"></i>', self.schemes_js)
        # Check onclick handler triggers modal
        self.assertIn('schemesOpenModal(${scheme.id})', self.schemes_js)

    def test_short_summary_and_benefit_badge_helpers(self):
        """Helper functions must extract key subsidy percentage, benefits, and 2-4 line short summary."""
        self.assertIn('function extractSchemeBenefitBadge', self.schemes_js)
        self.assertIn('function getSchemeShortSummary', self.schemes_js)
        self.assertIn('function formatShortDept', self.schemes_js)

    def test_full_details_in_modal(self):
        """Modal must display full description, benefits, eligibility, documents, process, portal link, and helpline."""
        self.assertIn('Objective &amp; Scheme Overview', self.schemes_js)
        self.assertIn('Financial Assistance &amp; Subsidies', self.schemes_js)
        self.assertIn('Eligibility Criteria', self.schemes_js)
        self.assertIn('Required Application Documents', self.schemes_js)
        self.assertIn('Application Process &amp; How to Apply', self.schemes_js)
        self.assertIn('Official Application Portal', self.schemes_js)
        self.assertIn('9380448143', self.schemes_js)

    def test_css_uniform_height_and_styling(self):
        """CSS rules must ensure uniform card height, line clamp, and reference card styling."""
        self.assertIn('.schemes-cards-grid', self.farmer_css)
        self.assertIn('minmax(300px, 1fr)', self.farmer_css)
        self.assertIn('.scheme-card', self.farmer_css)
        self.assertIn('-webkit-line-clamp: 2', self.farmer_css)  # title clamp
        self.assertIn('-webkit-line-clamp: 3', self.farmer_css)  # summary clamp
        self.assertIn('.scheme-btn-view-details', self.farmer_css)

    def test_agriculture_news_untouched(self):
        """Agriculture News section must remain 100% untouched and functional."""
        self.assertIn('window.agricultureNewsPage = function ()', self.features_js)
        self.assertIn('function newsCard(item)', self.features_js)
        self.assertIn('<article class="ag-news-card" data-news-open="', self.features_js)
        self.assertIn('View Details <i class="fa-solid fa-arrow-right"></i>', self.features_js)

    def test_cache_busters_bumped(self):
        """Cache busters in dashboard-farmer.html must be updated."""
        self.assertIn('farmer.css?v=22', self.html)
        self.assertIn('schemes.js?v=18', self.html)

if __name__ == '__main__':
    unittest.main()
