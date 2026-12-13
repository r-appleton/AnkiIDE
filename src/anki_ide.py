import sys
from pathlib import Path

from args import parse_args
from model.collector import Collector
from model.datamodel import Datamodel
from model.files.include import Include
from model.settings import Settings
from ui.model.collector import GuiCollector

from shell import CommandLineShell
from ui.window.window import AnkiIdeMainWindow


# ============================================================
# main
# ============================================================

def _get_include_by_name(name: str) -> Include:
    available = {i.filename: i for i in Datamodel.instance.includes}
    if name not in available:
        print(f'    unknown include - select one of: {', '.join(sorted(available.keys()))}')
        exit(1)
    return available[name]


def main() -> None:
    args = parse_args()

    if args.find is None and args.uses is None and args.update is None and not args.interactive:
        # --------------------------------------------------------
        # use GUI (nb. GUI always defaults to writable)
        # --------------------------------------------------------
        with Settings(args.config, True):
            with Datamodel(GuiCollector):
                app, window = AnkiIdeMainWindow.init()
                window.show()
                app.exec()
    else:
        # --------------------------------------------------------
        # use command line
        # --------------------------------------------------------
        with Settings(args.config, args.apply):
            with Datamodel(Collector):
                shell = CommandLineShell()

                if args.interactive:
                    # --------------------------------------------------------
                    # run as an interactive script
                    # --------------------------------------------------------
                    shell.run()
                else:
                    # --------------------------------------------------------
                    # run as a single action script
                    # --------------------------------------------------------
                    if args.find is not None:
                        shell.cmd_find(args.find)
                    elif args.uses is not None:
                        shell.cmd_uses(_get_include_by_name(args.uses))
                    elif args.update is not None:
                        Datamodel.instance.collection.update(_get_include_by_name(args.update))

                        if not Settings.instance.apply:
                            print('DRY RUN — nothing has been changed.')
                            print()
                            print('To actually update Anki, run:')
                            print(f'    {Path(__file__).name} {' '.join(sys.argv[1:])} --apply')
                            print()
                        else:
                            shell.cmd_save()
                    else:
                        print('Nothing specified to do.')

if __name__ == '__main__':
    main()
