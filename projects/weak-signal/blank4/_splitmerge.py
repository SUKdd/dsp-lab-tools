import pypdf
src = r'weak_signal\blank4\微弱信号_四份合并_打印(文字留白).pdf'
r = pypdf.PdfReader(src)
n = r.get_num_pages()

odd = pypdf.PdfWriter()
even = pypdf.PdfWriter()

for i in range(n):
    if (i+1) % 2 == 1:
        odd.add_page(r.pages[i])
    else:
        even.add_page(r.pages[i])

with open('merge_odd.pdf','wb') as f: odd.write(f)
with open('merge_even.pdf','wb') as f: even.write(f)
print('total', n, '| odd', len(odd.pages), '| even', len(even.pages))