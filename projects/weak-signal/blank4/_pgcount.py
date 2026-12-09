import pypdf, os
f = r'weak_signal\blank4\微弱信号_四份合并_打印(文字留白).pdf'
r = pypdf.PdfReader(f)
print('file:', os.path.basename(f))
print('pages:', r.get_num_pages())
print('size:', os.path.getsize(f))