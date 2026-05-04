#!/usr/bin/env python3
import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Set

try:
    import pyflp
    from tqdm import tqdm
except ImportError:
    print("Error: pyflp or tqdm not installed. Run 'pip install pyflp tqdm'")
    sys.exit(1)

def translate_windows_path(path: str) -> str:
    r"""
    Translates a Windows path (e.g., C:\Users\...) to a WSL path (/mnt/c/Users/...).
    """
    # Check if it looks like a Windows path (e.g., C:\ or D:/)
    match = re.match(r'^([a-zA-Z]):[\\/](.*)', path)
    if match:
        drive = match.group(1).lower()
        rest = match.group(2).replace('\\', '/')
        return f"/mnt/{drive}/{rest}"
    return path

def get_flp_files(root_paths: List[str]) -> List[Path]:
    """
    Recursively finds all .flp files in the given root paths.
    """
    flp_files = []
    for root in root_paths:
        translated_root = translate_windows_path(root)
        path_obj = Path(translated_root)
        
        if not path_obj.exists():
            print(f"Warning: Path does not exist: {translated_root} (Original: {root})")
            continue
            
        if path_obj.is_file():
            if path_obj.suffix.lower() == '.flp':
                flp_files.append(path_obj)
        else:
            print(f"Searching for .flp files in: {translated_root}...")
            flp_files.extend(list(path_obj.rglob("*.flp")))
            
    return flp_files

def parse_flp(file_path: Path) -> Set[str]:
    """
    Parses an .flp file and returns a set of unique plugin names.
    Includes both Generators (Channel Rack) and Effects (Mixer).
    """
    plugins = set()
    try:
        project = pyflp.parse(str(file_path))
        
        # 1. Extract Generators (Instruments/Samplers in Channel Rack)
        if hasattr(project, 'channels'):
            for channel in project.channels:
                try:
                    if hasattr(channel, 'plugin') and channel.plugin:
                        # Some plugins have a .name, others might be native
                        name = getattr(channel.plugin, 'name', None)
                        if name:
                            plugins.add(name)
                except:
                    continue

        # 2. Extract Effects (Mixer Slots)
        if hasattr(project, 'mixer'):
            for track in project.mixer:
                # In PyFLP, the track (Insert) is itself an iterable of Slots
                try:
                    for slot in track:
                        try:
                            if hasattr(slot, 'plugin') and slot.plugin:
                                name = getattr(slot.plugin, 'name', None)
                                if name:
                                    plugins.add(name)
                                elif hasattr(slot, 'name') and slot.name:
                                    # Fallback if plugin name is empty but slot has a name
                                    plugins.add(slot.name)
                        except:
                            continue
                except:
                    continue
                    
    except Exception as e:
        # print(f"Fatal error parsing {file_path}: {e}")
        pass
        
    return plugins

def main():
    parser = argparse.ArgumentParser(description="Scan FL Studio projects for used plugins.")
    parser.add_argument("paths", nargs="+", help="Windows or WSL paths to scan (recursive).")
    parser.add_argument("-o", "--output", default="plugins_report.json", help="Output JSON file path.")
    
    args = parser.parse_args()
    
    # 1. Discovery
    all_files = get_flp_files(args.paths)
    total_files = len(all_files)
    
    if total_files == 0:
        print("No .flp files found in the provided paths.")
        return

    print(f"Found {total_files} projects. Starting analysis...")
    
    # 2. Analysis
    report_data = {
        "stats": {
            "total_projects_scanned": total_files,
            "unique_plugins_found": 0
        },
        "plugins": {}
    }
    
    # Using tqdm for progress tracking
    for flp_path in tqdm(all_files, desc="Scanning projects", unit="file"):
        project_plugins = parse_flp(flp_path)
        
        # We store the path as a string. 
        # For the report, we might want to keep the original Windows style or WSL style.
        # Let's keep the absolute path used for the scan.
        str_path = str(flp_path)
        
        for plugin_name in project_plugins:
            if not plugin_name: continue
            
            if plugin_name not in report_data["plugins"]:
                report_data["plugins"][plugin_name] = {
                    "count": 0,
                    "found_in": []
                }
            
            report_data["plugins"][plugin_name]["count"] += 1
            report_data["plugins"][plugin_name]["found_in"].append(str_path)

    # 3. Finalize Stats
    report_data["stats"]["unique_plugins_found"] = len(report_data["plugins"])
    
    # 4. Export
    output_path = Path(args.output)
    
    # If using the default filename, add a timestamp to make it unique
    if args.output == "plugins_report.json":
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(f"plugins_report_{timestamp}.json")
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=4, ensure_ascii=False)
        print(f"\nScan complete! Report saved to: {output_path.absolute()}")
        print(f"Total Unique Plugins: {report_data['stats']['unique_plugins_found']}")
    except Exception as e:
        print(f"Error saving report: {e}")

if __name__ == "__main__":
    main()
