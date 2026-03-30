"""
合并 markdown，以便于导出 PDF
"""
import os
import re
import argparse
from urllib.parse import unquote

def split_and_merge(input_dir, output_dir, skip_lines):
    sidebar_path = os.path.join(input_dir, '_sidebar.md')
    if not os.path.exists(sidebar_path):
        print(f"Error: Cannot find {sidebar_path}")
        return

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    with open(sidebar_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()[skip_lines:]

    parts = []
    current_title = None
    current_files = []
    part_counter = 1

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 解析 <strong> 标签
        part_match = re.search(r'<strong>(.*?)</strong>', line)
        if part_match:
            if current_title and current_files:
                parts.append({"title": current_title, "files": current_files})
                part_counter += 1
                current_files = []
            
            raw_title = part_match.group(1).strip()
            clean_title = re.sub(r'[\\/:：*?"<>|]', '_', raw_title)
            current_title = f"{part_counter:02d}_{clean_title}"
            continue

        # 解析 Markdown 文件路径
        link_match = re.search(r'\[.*?\]\((.*?\.md)(?:#.*?)?\)', line)
        if link_match:
            raw_path = link_match.group(1).lstrip('./')
            actual_path = unquote(raw_path)
            if actual_path not in current_files:
                current_files.append(actual_path)

    if current_title and current_files:
        parts.append({"title": current_title, "files": current_files})

    # 执行文件合并与写入
    print("Starting generation...\n" + "-"*30)
    for part in parts:
        output_filename = f"{part['title']}.md"
        output_filepath = os.path.join(output_dir, output_filename)
        
        with open(output_filepath, 'w', encoding='utf-8') as out_f:
            for md_file in part['files']:
                file_path = os.path.join(input_dir, md_file)
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as in_f:
                        out_f.write(in_f.read())
                        out_f.write('\n\n<div style="page-break-after: always;"></div>\n\n')
                else:
                    print(f"Warning: File not found {file_path}, skipped.")
        
        print(f"Generated: {output_filepath}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Merge Docsify markdown files based on _sidebar.md")
    parser.add_argument('-i', '--input-dir', type=str, default='docs', help='Directory containing _sidebar.md')
    parser.add_argument('-o', '--output-dir', type=str, default='docs_merged', help='Output directory for merged files')
    parser.add_argument('-s', '--skip-lines', type=int, default=3, help='Lines to skip at the beginning of _sidebar.md')
    
    args = parser.parse_args()
    split_and_merge(args.input_dir, args.output_dir, args.skip_lines)
