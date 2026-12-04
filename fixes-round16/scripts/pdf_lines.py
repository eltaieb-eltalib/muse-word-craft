"""Extract vector line/rect drawing ops from a PDF page's content stream."""
import re, zlib, sys

def parse_xref(data):
    # find all objects: "N G obj ... endobj"
    objs = {}
    for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b', data):
        start = m.end()
        end = data.find(b'endobj', start)
        objs[(int(m.group(1)), int(m.group(2)))] = data[start:end]
    return objs

def get_page_contents(data, pageno):
    objs = parse_xref(data)
    # find Pages tree: find /Type /Page objects in order
    pages = []
    for key, body in objs.items():
        if b'/Type' in body and re.search(rb'/Type\s*/Page[^s]', body):
            pages.append((key, body))
    # order by object number is not reliable; use /Parent + /Kids order is complex.
    # Fallback: sort by the /Contents stream reference and use document order of appearance in file.
    # Simpler: find all page objects in file order (parse_xref returns in file order via finditer).
    pages = []
    for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b', data):
        start = m.end()
        end = data.find(b'endobj', start)
        body = data[start:end]
        if re.search(rb'/Type\s*/Page[^s]', body):
            pages.append(body)
    if pageno > len(pages):
        raise ValueError(f'only {len(pages)} pages found')
    body = pages[pageno - 1]
    m = re.search(rb'/Contents\s+(\d+)\s+(\d+)\s+R', body)
    if not m:
        m2 = re.search(rb'/Contents\s*\[(.*?)\]', body, re.S)
        refs = re.findall(rb'(\d+)\s+(\d+)\s+R', m2.group(1)) if m2 else []
    else:
        refs = [(m.group(1), m.group(2))]
    streams = []
    for r in refs:
        key = (int(r[0]), int(r[1]))
        ob = objs.get(key)
        if ob is None:
            continue
        sm = re.search(rb'stream\r?\n(.*?)endstream', ob, re.S)
        if sm:
            raw = sm.group(1)
            try:
                streams.append(zlib.decompress(raw))
            except Exception:
                streams.append(raw)
    return b'\n'.join(streams)

def lines_from_stream(content):
    """Return list of (op, coords) for m/l/re/S ops, tracking CTM roughly (ignore)."""
    # tokenize numbers and operators
    text = content.decode('latin-1')
    # find all path ops: numbers followed by m, l, re, S, s, f
    ops = []
    # regex for sequences: numbers then operator
    for m in re.finditer(r'((?:-?\d+\.?\d*\s+)+)(m|l|re|S|s|f|F|n|W|w|RG|rg|G|g|cm)\b', text):
        nums = [float(x) for x in m.group(1).split()]
        ops.append((m.group(2), nums))
    return ops

if __name__ == '__main__':
    path, pageno = sys.argv[1], int(sys.argv[2])
    data = open(path, 'rb').read()
    content = get_page_contents(data, pageno)
    print(f'content stream bytes: {len(content)}')
    ops = lines_from_stream(content)
    # print stroke ops (S) with their preceding path - just print all m/l/re
    for op, nums in ops:
        if op in ('m', 'l', 're'):
            print(op, nums)
