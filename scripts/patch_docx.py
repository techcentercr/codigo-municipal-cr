#!/usr/bin/env python3
"""Posprocesa el docx: parcha instrText PAGE -> \\* arabic y elimina <w:pgNumType/> vacío."""
import re, shutil, sys, zipfile

src = sys.argv[1]
tmp = src + ".tmp"

with zipfile.ZipFile(src, "r") as zin:
    entries = zin.namelist()
    data = {n: zin.read(n) for n in entries}

for n in list(data.keys()):
    if re.match(r"word/footer\d+\.xml$", n):
        xml = data[n].decode("utf-8")
        xml2 = re.sub(r"(<w:instrText[^>]*>)\s*PAGE\s*(</w:instrText>)",
                      r"\1 PAGE \\* arabic \\* MERGEFORMAT \2", xml)
        if xml2 != xml:
            print(f"parchado {n}")
        data[n] = xml2.encode("utf-8")
    elif n == "word/settings.xml":
        xml = data[n].decode("utf-8")
        if "<w:updateFields" in xml:
            xml = re.sub(r"<w:updateFields[^/]*/>", "", xml)
            print("updateFields retirado (evita doble render del TOC en LibreOffice)")
        data[n] = xml.encode("utf-8")
    elif n == "word/document.xml":
        xml = data[n].decode("utf-8")
        n_before = xml.count("<w:pgNumType/>")
        xml = xml.replace("<w:pgNumType/>", "")
        if n_before:
            print(f"eliminados {n_before} <w:pgNumType/> vacíos")
        # La entrada 1 queda duplicada dentro del párrafo del campo TOC
        # (hipervínculo + PAGEREF sin resultado en caché). Se elimina para que
        # la caché del campo sean solo las 10 entradas literales.
        m = re.search(r"<w:instrText[^>]*>TOC [^<]*</w:instrText>.*?<w:p>", xml, re.S)
        if m:
            pini = xml.rfind("<w:p>", 0, m.end() - 6)
            if pini == -1:
                pini = xml.rfind("<w:p ", 0, m.end() - 6)
            pfin = xml.find("</w:p>", m.end())
            par = xml[pini:pfin]
            par2 = re.sub(r"<w:hyperlink\b.*</w:hyperlink>", "", par, flags=re.S)
            if par2 != par:
                xml = xml[:pini] + par2 + xml[pfin:]
                print("entrada duplicada del campo TOC eliminada")
        data[n] = xml.encode("utf-8")

with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for n in entries:
        zout.writestr(n, data[n])
shutil.move(tmp, src)
print("patch OK:", src)
