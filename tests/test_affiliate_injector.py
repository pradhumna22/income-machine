# tests/test_affiliate_injector.py
from tools.affiliate_injector import AffiliateInjector

def test_injects_link_for_keyword(tmp_path):
    links_file = tmp_path / "affiliate_links.json"
    links_file.write_text('{"elevenlabs": "https://elevenlabs.io/?via=test"}')
    injector = AffiliateInjector(links_path=str(links_file))
    html = "<p>Use elevenlabs for voice generation.</p>"
    result = injector.inject(html)
    assert 'href="https://elevenlabs.io/?via=test"' in result

def test_does_not_double_inject(tmp_path):
    links_file = tmp_path / "affiliate_links.json"
    links_file.write_text('{"elevenlabs": "https://elevenlabs.io/?via=test"}')
    injector = AffiliateInjector(links_path=str(links_file))
    already_linked = '<p><a href="https://elevenlabs.io/?via=test">elevenlabs</a> is great.</p>'
    result = injector.inject(already_linked)
    assert result.count('href=') == 1
