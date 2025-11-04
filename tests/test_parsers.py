import unittest
import json
from parsers import (
    parse_sublist3r,
    parse_theharvester,
    parse_dnsrecon,
    parse_whatweb,
    parse_nmap,
    parse_sherlock,
)
from models import Subdomain, Email, ProfileURL, DNSRecordData, TechnologyData, NmapResult, Port

class TestParsers(unittest.TestCase):

    def test_parse_sublist3r(self):
        """Tests the regex-based parsing for Sublist3r."""
        mock_output = """
        sub1.example.com
        sub2.example.com
        -..-.
        another-sub.example.co.uk
        """
        results = parse_sublist3r(mock_output)
        self.assertEqual(len(results), 4)
        self.assertIn(Subdomain(value="sub1.example.com"), results)
        self.assertIn(Subdomain(value="sub2.example.com"), results)
        self.assertIn(Subdomain(value="another-sub.example.co.uk"), results)
        self.assertIn(Subdomain(value="-..-."), results)

    def test_parse_theharvester(self):
        """Tests JSON parsing for theHarvester."""
        mock_output = json.dumps({
            "hosts": ["api.example.com", "www.example.com"],
            "emails": ["admin@example.com"]
        })
        results = parse_theharvester(mock_output)
        self.assertEqual(len(results["subdomains"]), 2)
        self.assertEqual(len(results["emails"]), 1)
        self.assertIn(Subdomain(value="api.example.com"), results["subdomains"])
        self.assertIn(Email(value="admin@example.com"), results["emails"])

    def test_parse_dnsrecon(self):
        """Tests JSON parsing for DnsRecon."""
        mock_output = json.dumps([
            {"type": "A", "ip": "192.168.1.1"},
            {"type": "MX", "target": "mail.example.com"}
        ])
        results = parse_dnsrecon(mock_output)
        self.assertEqual(len(results), 2)
        self.assertIn(DNSRecordData(record_type="A", value="192.168.1.1"), results)
        self.assertIn(DNSRecordData(record_type="MX", value="mail.example.com"), results)

    def test_parse_whatweb(self):
        """Tests JSON stream parsing for WhatWeb."""
        mock_output = '{"plugins": {"Apache": {"version": ["2.4.29"]}}}\n{"plugins": {"Country": {"string": ["UNITED STATES"]}}}'
        results = parse_whatweb(mock_output)
        self.assertEqual(len(results), 2)
        self.assertIn(TechnologyData(name="Apache", version="2.4.29", description=None), results)
        self.assertIn(TechnologyData(name="Country", version=None, description="UNITED STATES"), results)

    def test_parse_nmap(self):
        """Tests XML parsing for Nmap."""
        # Using a single line to avoid whitespace issues with ET.fromstring
        mock_output = '<?xml version="1.0"?><nmaprun><host><address addr="127.0.0.1" addrtype="ipv4"/><ports><port protocol="tcp" portid="80"><state state="open"/><service name="http" product="Apache httpd"/></port><port protocol="tcp" portid="443"><state state="closed"/></port></ports></host></nmaprun>'
        result = parse_nmap(mock_output)
        self.assertEqual(result.ip_address, "127.0.0.1")
        self.assertEqual(len(result.ports), 1)
        self.assertEqual(result.ports[0], Port(port=80, service="http", banner="Apache httpd"))

    def test_parse_sherlock(self):
        """Tests JSON parsing for Sherlock."""
        mock_output = json.dumps({
            "Github": {"status": "FOUND", "url_user": "https://github.com/example"},
            "Twitter": {"status": "NOT_FOUND"}
        })
        results = parse_sherlock(mock_output)
        self.assertEqual(len(results), 1)
        self.assertIn(ProfileURL(value="https://github.com/example"), results)

if __name__ == '__main__':
    unittest.main()
