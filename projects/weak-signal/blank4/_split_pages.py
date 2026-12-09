import pypdf, glob, os

files = sorted(glob.glob(os.path.join(r'weak_signal\blank4', '*.pdf')))
for f in files:
    try:
        n = pypdf.PdfReader(f).get_num_pages()
        print(os.path.basename(f), '| pages=', n, '| size=', os.path.getsize(f))
    except Exception as e:
        print('ERR', os.path.basename(f), e)