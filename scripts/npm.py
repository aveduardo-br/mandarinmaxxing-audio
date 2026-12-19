"""Build the npm package that lets the review page play the words.

A page on claude.ai can't load audio from another site, but it can load a script from
cdn.jsdelivr.net/npm/. So each recording becomes a small script, w/<code points>.js, that puts
the MP3 as base64 in `self.MMXA[word]`. The page loads only the word it plays.

    python3 scripts/npm.py      writes npm/ (package.json, README.md, w/*.js)
    cd npm && npm publish       once, from an npm account (npm login first)

Raise "version" below before publishing new or changed recordings.
"""
import base64
import json
import os
import shutil

VERSION = '1.0.0'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'npm')


def name(word):
    return '-'.join(f'{ord(c):x}' for c in word)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, 'w'))
    words = sorted(f[:-4] for f in os.listdir(os.path.join(ROOT, 'audio')) if f.endswith('.mp3'))
    for w in words:
        data = base64.b64encode(open(os.path.join(ROOT, 'audio', w + '.mp3'), 'rb').read()).decode()
        open(os.path.join(OUT, 'w', name(w) + '.js'), 'w', encoding='utf-8').write(
            '(self.MMXA=self.MMXA||{})[' + json.dumps(w, ensure_ascii=True) + ']="' + data + '";\n')
    json.dump({'name': 'mandarinmaxxing-audio', 'version': VERSION,
               'description': 'Recordings of the HSK words for the mandarinmaxxing review page, one small script per word.',
               'license': 'SEE LICENSE IN LICENSE', 'files': ['w/', 'README.md', 'LICENSE'],
               'repository': {'type': 'git', 'url': 'https://github.com/aveduardo-br/mandarinmaxxing-audio'}},
              open(os.path.join(OUT, 'package.json'), 'w'), indent=2)
    open(os.path.join(OUT, 'README.md'), 'w').write(
        '# mandarinmaxxing-audio\n\nOne recording for each HSK word, as a script the review page of the '
        '[mandarinmaxxing](https://github.com/aveduardo-br/mandarinmaxxing) skill loads from jsDelivr: '
        '`w/<the word\'s code points in hex, joined by ->.js` sets `self.MMXA[word]` to the MP3 in base64.\n\n'
        'Made from https://github.com/aveduardo-br/mandarinmaxxing-audio, under the same terms.\n')
    shutil.copy(os.path.join(ROOT, 'LICENSE'), OUT)
    print(f'npm/: {len(words)} words. Now: cd npm && npm publish')


if __name__ == '__main__':
    main()
