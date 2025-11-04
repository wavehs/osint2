import json
import re
import xml.etree.ElementTree as ET
from typing import List, Union, Dict, Any

from models import (
    Subdomain,
    Email,
    IPAddress,
    ProfileURL,
    DNSRecordData,
    TechnologyData,
    NmapResult,
    Port,
)

# Golden Rule: JSON/XML > Regex. Use structured output whenever possible.

def parse_sublist3r(output: str) -> List[Subdomain]:
    """
    Parses the output of Sublist3r by splitting by newlines.
    This is more robust than a regex for this particular tool's output.
    """
    lines = output.strip().split('\n')
    # Filter out any lines that are not valid subdomains (e.g., status messages)
    subdomains = [line.strip() for line in lines if '.' in line]
    return [Subdomain(value=sub) for sub in set(subdomains)]

def parse_theharvester(json_output: str) -> Dict[str, List[Union[Subdomain, Email, IPAddress]]]:
    """
    Parses the JSON output from theHarvester.
    """
    results: Dict[str, List[Union[Subdomain, Email, IPAddress]]] = {
        "subdomains": [],
        "emails": [],
        "ip_addresses": [],
    }

    try:
        data = json.loads(json_output)
        if "hosts" in data:
            results["subdomains"] = [Subdomain(value=host) for host in data.get("hosts", [])]
        if "emails" in data:
            results["emails"] = [Email(value=email) for email in data.get("emails", [])]
        # theHarvester sometimes puts IPs in the 'hosts' list, so we can add IP parsing here if needed.
        # For now, we assume hosts are subdomains.

    except json.JSONDecodeError:
        print("Error decoding theHarvester JSON output.")

    return results

def parse_dnsrecon(json_output: str) -> List[DNSRecordData]:
    """
    Parses the JSON output from DnsRecon.
    """
    records = []
    try:
        data = json.loads(json_output)
        for record in data:
            if "target" in record or "ip" in record:
                records.append(
                    DNSRecordData(
                        record_type=record.get("type", "UNKNOWN"),
                        value=record.get("target") or record.get("ip") or record.get("strings", "")
                    )
                )
    except json.JSONDecodeError:
        print("Error decoding DnsRecon JSON output.")

    return records


def parse_whatweb(json_output: str) -> List[TechnologyData]:
    """
    Parses the JSON output from WhatWeb.
    """
    tech = []
    try:
        # WhatWeb can output multiple JSON objects in a stream
        for line in json_output.strip().split('\n'):
            data = json.loads(line)
            if "plugins" in data:
                for name, plugin_data in data["plugins"].items():
                    version = plugin_data.get("version")
                    description = plugin_data.get("string")
                    tech.append(
                        TechnologyData(
                            name=name,
                            version=version[0] if isinstance(version, list) else version,
                            description=description[0] if isinstance(description, list) else description,
                        )
                    )
    except json.JSONDecodeError:
        print("Error decoding WhatWeb JSON output.")

    return tech

def parse_nmap(xml_output: str) -> NmapResult:
    """
    Parses the XML output from Nmap (-oX).
    """
    result = NmapResult(ip_address="", ports=[])
    try:
        root = ET.fromstring(xml_output)

        host_node = root.find('host')
        if host_node is None:
            return result # No host found in output

        for addr_node in host_node.findall('address'):
            if addr_node.get('addrtype') == 'ipv4':
                result.ip_address = addr_node.get('addr')
                break # Found the IPv4 address

        ports_node = host_node.find('ports')
        if ports_node is not None:
            for port_node in ports_node.findall('port'):
                state_node = port_node.find('state')
                if state_node is not None and state_node.attrib['state'] == 'open':
                    service_node = port_node.find('service')
                    port_data = Port(
                        port=int(port_node.attrib['portid']),
                        service=service_node.attrib.get('name', 'unknown') if service_node is not None else 'unknown',
                        banner=service_node.attrib.get('product', '') if service_node is not None else ''
                    )
                    result.ports.append(port_data)

    except ET.ParseError:
        print("Error parsing Nmap XML output.")

    return result

def parse_sherlock(json_output: str) -> List[ProfileURL]:
    """
    Parses the JSON output from Sherlock.
    Note: Sherlock's --json flag writes to a file, not stdout.
    The transform will need to handle reading this file.
    This parser assumes the file content is passed as the json_output string.
    """
    urls = []
    try:
        data = json.loads(json_output)
        for site, result in data.items():
            if result.get("status") == "FOUND" and "url_user" in result:
                urls.append(ProfileURL(value=result["url_user"]))
    except json.JSONDecodeError:
        print("Error decoding Sherlock JSON output.")

    return urls
