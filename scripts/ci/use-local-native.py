#!/usr/bin/env python3
"""Use the just-built CI artifact, without invoking a released-artifact resolver."""

import argparse
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--test-support-object", type=Path)
args = parser.parse_args()

manifest = Path("Package.swift")
text, count = re.subn(
    r'\.binaryTarget\(\s*name:\s*"libvlc"[^)]*\)',
    '.binaryTarget(name: "libvlc", path: "Vendor/libvlc.xcframework")',
    manifest.read_text(),
)
if count != 1 or not Path("Vendor/libvlc.xcframework/Info.plist").is_file():
    raise SystemExit("Expected one native target and a complete local XCFramework.")
if args.test_support_object is not None:
    support_object = args.test_support_object.resolve()
    if not support_object.is_file():
        parser.error("test support object does not exist")
    object_flag = json.dumps(str(support_object), ensure_ascii=False)
    text, count = re.subn(
        r'(\.testTarget\(\s*name:\s*"SwiftVLCTests",.*?'
        r'\n      swiftSettings:\s*\[.*?\n      \])(\s*\n    \))',
        lambda match: (
            f'{match[1]},\n      linkerSettings: [.unsafeFlags([{object_flag}])]'
            f'{match[2]}'
        ),
        text,
        flags=re.DOTALL,
    )
    if count != 1:
        raise SystemExit("Expected one SwiftVLCTests target for the support object.")
manifest.write_text(text)
