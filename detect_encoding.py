import sys
from pathlib import Path

p = Path(r"C:/Users/minam/AppData/Local/Python/新しいフォルダー/media/uploads/フォントのライセンスについて.txt")
data = p.read_bytes()
print('File:', p)
print('Size:', len(data))
print('First 64 bytes (hex):', data[:64].hex())

encodings = ['utf-8', 'cp932', 'euc_jp', 'iso2022_jp']
for enc in encodings:
    try:
        text = data.decode(enc)
        print('\nDecoded with', enc)
        print(text[:400])
    except Exception as e:
        print('\nFailed to decode with', enc, ':', e)

print('\nDone')
