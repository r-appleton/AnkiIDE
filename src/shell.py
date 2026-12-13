import logging
import traceback

from model.datamodel import Datamodel
from model.files.include import Include
from model.anki.note import NoteType
from model.settings import Settings
from model.anki.side import CardTemplateSide
from model.anki.template import CardTemplate

DASHLEN = 60


# ============================================================
# interactive workspace
# ============================================================

class CommandLineShell:
    @staticmethod
    def _get_command_argument(prompt: str) -> str | None:
        try:
            text = input(prompt).strip()
            return None if text == '' else text
        except (EOFError, KeyboardInterrupt):
            print()
            return None

    @staticmethod
    def _select_command_argument(prompt: str,
                                 choices: dict[str, NoteType | CardTemplate | CardTemplateSide | Include]) \
            -> NoteType | CardTemplate | CardTemplateSide | Include | None:
        try:
            print(prompt)
            keys = list(choices.keys())
            options = []
            for i in range(0, len(keys)):
                options.append(f'({i + 1}) {keys[i]}')
            for option in options:
                print(f'    {option}')
            selected = int(input('... ').strip())
            return choices[keys[selected - 1]]
        except (EOFError, KeyboardInterrupt, ValueError, IndexError):
            print()
            return None

    def __init__(self):
        self._commands = {
            'cards': self.cmd_cards,
            'diffs': self.cmd_diffs,
            'find': self.cmd_find,
            'help': self._cmd_help,
            'notes': self.cmd_notes,
            'replace': self.cmd_replace,
            'reset': self.cmd_reset,
            'revert': self.cmd_reset,
            'save': self.cmd_save,
            'stats': self.cmd_stats,
            'update': self.cmd_update,
            'uses': self.cmd_uses,
            'verbose': self.cmd_verbose
        }

    def run(self) -> None:
        print()
        print('=' * DASHLEN)
        print('    Anki shared template text updater')
        print('=' * DASHLEN)
        print()
        print(f'Connecting to Anki... (AnkiConnect version: {Datamodel.instance.collection.version})')
        print(f'    {len(Datamodel.instance.collection.data)} note types found')
        print()
        self._cmd_help()

        while True:
            try:
                command = input('> ').strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break

            if command != '':
                command = command.lower()
                if command in ('quit', 'exit'):
                    break
                else:
                    handler = self._commands.get(command)
                    if handler is None:
                        print(f'Unknown command: {command}')
                        continue
                    try:
                        handler()
                    except Exception as x:
                        print()
                        tb = traceback.extract_tb(x.__traceback__)[-1]
                        print(f'    ERROR: {x}\n    {tb.filename} line {tb.lineno}\n        {tb.line}')

    @staticmethod
    def _cmd_help() -> None:
        print('Available commands:')
        print()
        print('    help              Show this help')
        print('    exit              Exit')
        print('    quit              Exit')
        print('    verbose on|off    Set/clear verbose logging')
        print('    ' + '-' * DASHLEN)
        print('    notes             Show all note types')
        print('    cards             Show all cards for selected note type')
        print('    stats             Show current situation')
        print('    diffs             Show all pending changes for selected card side')
        print('    ' + '-' * DASHLEN)
        print('    find    text      Search for text in all card templates')
        print('    replace old new   Replace old text with new in all card templates')
        print('    uses    block     Search all card templates for where the included block is used')
        print('    update  block     Update included block')
        print('    ' + '-' * DASHLEN)
        print('    reset             Discard all pending changes')
        print('    revert            Discard all pending changes')
        print('    save              Save all pending changes')
        print()

    @staticmethod
    def cmd_verbose() -> None:
        text = CommandLineShell._get_command_argument('... state: ')
        if text is None:
            return
        logging.getLogger().setLevel(logging.DEBUG if text.lower() in ['on', 'true'] else logging.INFO)
        level = logging.getLevelName(logging.getLogger().getEffectiveLevel())
        logging.info(f'logging now at: {level}')
        Settings.instance.logging = level.lower()

    @staticmethod
    def cmd_stats() -> None:
        data = Datamodel.instance.collection.stats()
        print()
        print('-' * DASHLEN)
        print('    SUMMARY')
        print('-' * DASHLEN)
        print(f'    Note types:                 {data.total_models}')
        print(f'    Card templates - total:     {data.total_templates}')
        print(f'    Card templates - not saved: {data.changed_templates}')
        print()
        print(f'    Common blocks - total:      {data.total_injections}')
        print(f'    Common blocks - new:        {data.new_injections}')
        print(f'    Common blocks - deleted:    {data.deleted_injections}')
        print()

    @staticmethod
    def cmd_notes() -> None:
        models = {m.name: m for m in Datamodel.instance.collection}
        if not models:
            print('No note types exist')
        else:
            print('-' * DASHLEN)
            print(f'    Note types')
            print('-' * DASHLEN)
            for model in models:
                print(f'    {model}')

    @staticmethod
    def cmd_cards() -> None:
        models = {m.name: m for m in Datamodel.instance.collection}
        if not models:
            print('No note types exist')
            return
        elif len(models) == 1:
            model = list(models.values())[0]
        else:
            model = CommandLineShell._select_command_argument('... models: ', models)

        if model is not None:
            print('-' * DASHLEN)
            print(f'    {model}')
            print('-' * DASHLEN)
            for template in model.templates:
                print(f'    {template}')

    @staticmethod
    def cmd_diffs() -> None:
        models = {m.name: m for m in Datamodel.instance.collection if m.dirty}
        if not models:
            print('Nothing has changed')
            return
        elif len(models) == 1:
            model = list(models.values())[0]
        else:
            model = CommandLineShell._select_command_argument('... models: ', models)

        if model is not None:
            templates = {t.name: t for t in model.templates if t.dirty}
            if len(templates) == 1:
                template = list(templates.values())[0]
            else:
                template = CommandLineShell._select_command_argument(f'... {model}: ', templates)

            if template is not None:
                sides = {s.name: s for s in template.sides if s.dirty}
                if len(sides) == 1:
                    side = list(sides.values())[0]
                else:
                    side = CommandLineShell._select_command_argument(f'... {model} / {template}: ', sides)

                if side is not None:
                    print('-' * DASHLEN)
                    print(f'    {side.fullname()}')
                    print('-' * DASHLEN)
                    print(side.diffs().comparison)

    @staticmethod
    def cmd_find(text: str = None) -> None:
        if text is None:
            text = CommandLineShell._get_command_argument('... search for: ')
        if text is not None:
            print()
            results = Datamodel.instance.collection.find(text)
            if len(results):
                for result in results:
                    if isinstance(result, NoteType):
                        print(f'    {result} (styling)')
                    else:
                        print(f'    {result.fullname()}')
            else:
                print('    --- none ---')
            print()

    @staticmethod
    def cmd_replace() -> None:
        old = CommandLineShell._get_command_argument('... search for  : ')
        if old is None:
            return
        new = CommandLineShell._get_command_argument('... replace with: ')
        if new is None:
            return
        print()
        Datamodel.instance.collection.replace(old, new)

    @staticmethod
    def cmd_uses(include: Include | None = None) -> None:
        if include is None:
            includes = {i.filename: i for i in Datamodel.instance.includes}
            include = CommandLineShell._select_command_argument('... include: ', includes)
        if include is not None:
            print()
            sides = Datamodel.instance.collection.uses(include)
            if len(sides):
                for side in sides:
                    print(f'    {side.fullname()}')
            else:
                print('    --- none ---')

    @staticmethod
    def cmd_update() -> None:
        includes = {i.filename: i for i in Datamodel.instance.includes}
        include = CommandLineShell._select_command_argument('... include: ', includes)
        if include is not None:
            Datamodel.instance.collection.update(include)

    def cmd_reset(self) -> None:
        if not Datamodel.instance.dirty:
            print('Nothing needs resetting.')
        else:
            print()
            Datamodel.instance.revert()
            self.cmd_stats()

    @staticmethod
    def cmd_save() -> None:
        if not Datamodel.instance.dirty:
            print('Nothing needs saving.')
        else:
            print('    Applying changes...')
            print()
            print('-' * DASHLEN)
            print('    SAVED')
            print('-' * DASHLEN)
            Datamodel.instance.apply()
            print()
            print('Sync Anki after this so the updated templates reach AnkiDroid.')
            print()
