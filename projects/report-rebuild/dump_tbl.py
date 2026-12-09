# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from docx import Document
from lxml import etree

tpl = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\实验报告模板\实验报告模板_杜城_240412240.docx"
doc = Document(tpl)

# dump cover table raw XML (pretty)
tbl = doc.tables[0]
xml = etree.tostring(tbl._tbl, pretty_print=True, encoding='unicode')
print(xml)