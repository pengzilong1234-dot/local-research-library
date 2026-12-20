#!/usr/bin/env python3
"""End-to-end checks on an original two-page PDF generated in a temporary directory."""
import importlib.util
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / 'skills/local-paper-nav/scripts/cards.py'
spec = importlib.util.spec_from_file_location('cards', SCRIPT)
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)


def sample_pdf():
    # A reference to Fig. 2 on page 1, the actual plot and caption on page 2.
    p1 = (b'BT /F1 20 Tf 48 720 Td (Synthetic spacing example) Tj '
          b'0 -44 Td /F1 12 Tf (The reference case has a fixed wavenumber.) Tj '
          b'0 -22 Td (The shift changes sign in Fig. 2.) Tj ET')
    p2 = (b'0.1 0.2 0.25 RG 1 w 110 680 m 110 445 l 486 445 l S '
          b'110 532 m 486 532 l S 0.05 0.45 0.44 rg '
          b'150 532 44 24 re f 266 532 44 60 re f 382 532 44 -68.4 re f '
          b'0 0 0 rg BT /F1 13 Tf 70 668 Td (rad) Tj 0 -140 Td (0) Tj '
          b'82 42 Td (0.8) Tj 116 32 Td (2.0) Tj 114 -152 Td (-2.28) Tj '
          b'-225 -25 Td (2 mm) Tj 116 0 Td (5 mm) Tj 115 0 Td (10 mm) Tj ET '
          b'BT /F1 12 Tf 70 380 Td (Figure 2. Phase at three probe spacings.) Tj '
          b'0 -22 Td (At 10 mm the principal phase is negative.) Tj ET')
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>',
               b'<< /Type /Pages /Count 2 /Kids [3 0 R 4 0 R] >>']
    for stream in (5,6):
        objects.append((f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] '
                        f'/Resources << /Font << /F1 7 0 R >> >> /Contents {stream} 0 R >>').encode())
    for text in (p1,p2):
        objects.append(b'<< /Length %d >>\nstream\n'%len(text) + text + b'\nendstream')
    objects.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    data = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i,obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(b'%d 0 obj\n'%i + obj + b'\nendobj\n')
    index = len(data)
    data.extend(b'xref\n0 8\n0000000000 65535 f \n')
    for offset in offsets:
        data.extend(b'%010d 00000 n \n'%offset)
    data.extend(b'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%index)
    return bytes(data)


def fill(doc):
    doc.update(title='Synthetic phase measurement', label='相位主值', authors=['Alex Example'],
               journal='Example', year='2026', topics=['探针测量'], aliases=['相位折回'],
               related=['notes.md'], copies=['copy.pdf'])
    g=doc['guide']
    g.update(kind='合成信号', heading='为什么相位变成负数？',
             lead='固定波数，探针间距为 10 mm 时相位主值约为 −2.28 rad。', highlight='−2.28 rad',
             method='比较三组间距。', limit='此处为单频演示。',
             claims=[dict(phrase='10 mm 时相位主值约为 −2.28 rad', source='synthetic', items=[1])])
    g['figs'][0].update(n=2, p=2, title='第三组变负', focus='哪一组为负？', read='第三根柱子低于零。',
                        caution='只看负值无法判定传播方向。', basis='示例图', sect='Results',
                        caption='Phase at three probe spacings', cropAt720=[68,110,600,454],
                        audit='第三组 10 mm 的相位主值约 −2.28 rad。',
                        refs=[dict(page=1,anchor='fixed wavenumber'),dict(page=2,anchor='principal phase is negative')])
    return doc


class Library(unittest.TestCase):
    def setUp(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.make_fixture()

    def make_fixture(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve() / 'test #1 文献'
        self.root.mkdir()
        self.pdf=self.root/'论文 #1.pdf'
        self.pdf.write_bytes(sample_pdf())
        shutil.copyfile(self.pdf,self.root/'copy.pdf')
        (self.root/'notes.md').write_text('Synthetic note only.',encoding='utf-8')
        self.note=cards.draft(self.root,'notes.md')
        self.save(self.note,self.read(self.note) | dict(note='Proof note',related=[self.pdf.name]))
        self.record=cards.draft(self.root,self.pdf.name)
        self.p=fill(self.read(self.record))
        self.save(self.record,self.p)

    @staticmethod
    def read(file):
        return json.loads(file.read_text('utf-8'))

    @staticmethod
    def save(file,data):
        file.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')

    def cli(self,action,success=True):
        args=[sys.executable,'-B','-X','utf8',str(SCRIPT),action,'--root',str(self.root)]
        r=subprocess.run(args,cwd=self.root,capture_output=True,encoding='utf-8',timeout=60)
        self.assertEqual(r.returncode==0,success,(r.stdout,r.stderr))
        return r.stdout+r.stderr

    def reject(self,reason):
        self.save(self.record,self.p)
        with self.assertRaisesRegex(ValueError,reason):
            cards.load_records(self.root,False)

    def test_end_to_end(self):
        self.assertIn('missing reviewer',self.cli('check',False))
        msg=self.cli('proof')
        self.assertIn(cards.fingerprint(self.p),msg)
        self.assertTrue((self.root/'paper-nav.proof.html').is_file())
        self.assertFalse((self.root/'paper-nav.html').exists())
        # Only this synthetic fixture gets a test review. Real cards need a source review.
        self.p['review']=dict(reviewer='synthetic test fixture',finding='negative third bar',
                              digest=cards.fingerprint(self.p))
        self.save(self.record,self.p)
        self.cli('check')
        self.cli('build')
        out=self.root/'paper-nav.html'
        rendered=out.read_text('utf-8')
        cat=json.loads(rendered.split(cards.START)[1].split('</script>')[0])
        self.assertFalse(cat['demo'])
        self.assertFalse(cat['proof'])
        self.assertNotIn('sample-1',rendered)
        self.assertNotIn(str(self.root),rendered)
        self.assertNotIn('negative third bar',rendered)
        self.assertEqual(len(cat['items']),3)
        item=next(i for i in cat['items'] if i['path']==self.pdf.name)
        self.assertEqual(item['related'],['notes.md'])
        f=item['guide']['figs'][0]
        self.assertEqual(f['p'],2)
        self.assertEqual(f['refPages'],[1,2])
        for size in ['small','large']:
            self.assertTrue((self.root/f[size]).read_bytes().startswith(b'\x89PNG'))
        self.assertNotEqual(f['small'],f['large'])
        self.cli('build')
        self.assertEqual(out.read_text('utf-8'),rendered)
        self.p['guide']['figs'][0]['read']='Rewritten after review'
        self.save(self.record,self.p)
        self.assertIn('stale',self.cli('build',False))
        self.assertEqual(out.read_text('utf-8'),rendered)

    def test_page_reference_is_not_caption(self):
        self.p['guide']['figs'][0]['p']=1
        self.reject('caption not found')

    def test_wrong_body(self):
        self.p['guide']['figs'][0]['refs'][0]['anchor']='missing evidence'
        self.reject('body anchor')

    def test_wrong_file(self):
        self.pdf.write_bytes(self.pdf.read_bytes()+b'\n')
        self.reject('version mismatch')

    def test_wrong_copy(self):
        (self.root/'copy.pdf').write_bytes(b'different')
        self.reject('version mismatch')

    def test_changed_claim(self):
        self.p['guide']['lead']=self.p['guide']['lead'].replace('10 mm','5 mm')
        self.reject('changed claim')

    def test_percent_without_base(self):
        self.p['guide']['lead']+='占比 10%。'
        self.reject('percentBase')

    def test_bad_target(self):
        self.p['related']=['not-registered.md']
        self.reject('Unresolved')

    def test_no_overwrite(self):
        file=self.root/'paper-nav.proof.html'
        file.write_text('Existing unrelated page',encoding='utf8')
        self.assertIn('Existing output',self.cli('proof',False))
        self.assertEqual(file.read_text('utf8'),'Existing unrelated page')

    def test_overflow_and_traversal(self):
        with self.assertRaises(ValueError):
            cards.located(self.root,'../other.pdf')
        with self.assertRaises(ValueError):
            cards.draft(self.root,self.pdf.name)
        self.p['guide']['figs'][0]['cropAt720']=[60,20,730,420]
        self.reject('invalid crop')


if __name__=='__main__':
    unittest.main(verbosity=2)
