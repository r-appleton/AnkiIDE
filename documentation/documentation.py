import markdown
from pathlib import Path

cd = Path(__file__).parent
doc_dir = cd.parent / 'resources' / 'help'

for file in cd.glob('*.md'):
    body = markdown.markdown(file.read_text(encoding='utf-8'),
                             extensions=['tables', 'fenced_code', 'toc', 'pymdownx.superfences'])

    document = f"""
    <!DOCTYPE html>
    <html>
        <head>
            <meta charset="UTF-8">
            <link href="help.css" rel="stylesheet"/>
        </head>
    <body>
    {body}
    </body>
    </html>
    """

    html_file = doc_dir / file.with_suffix('.html').name
    html_file.write_text(document, encoding='utf-8')

    print(f'generated: {html_file}')

print('finished generating help documentation')
