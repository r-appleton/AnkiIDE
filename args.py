import argparse
import logging
from argparse import Namespace


# ============================================================
# argument parsing
# ============================================================
def parse_args() -> Namespace:
    parser = argparse.ArgumentParser(
        description='Inject shared blocks into all Anki card templates using AnkiConnect.',
        epilog=(
            'Examples:\n'
            '  %(prog)s                    Dry run; make no changes\n'
            '  %(prog)s --find=xyz         Search for "xyz" in all card templates\n'
            '  %(prog)s --apply            Apply changes to Anki\n'
            '  %(prog)s --apply --verbose  Apply and show every template\n'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument('--apply',             action='store_true',help='Actually modify Anki. Without this option the script only reports what it would change.')
    parser.add_argument('--config',      '-c', default='data/config.json', help='Settings config file')
    parser.add_argument('--find',        '-f',                        help='Search for text in all card templates')
    parser.add_argument('--interactive', '-i', action='store_true',   help='Interactive mode')
    parser.add_argument('--logging',     '-l', default='info',        help='Logging level (default is info)')
    parser.add_argument('--update',      '-u',                        help='Update common include block in all templates')
    parser.add_argument('--uses',                                     help='Find templates that use the common include block')
    args =  parser.parse_args()

    if args.logging is not None:
        logging.basicConfig(format='%(levelname)s: %(message)s', level=args.logging.upper())

    return args