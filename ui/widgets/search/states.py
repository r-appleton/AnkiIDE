from ui.abstract_action import AbstractStateManager
from ui.widgets.search.search import SearchBox


class SearchTextExists(AbstractStateManager):
    def __init__(self, search: SearchBox):
        super().__init__()
        self.state = search.text != ''
        search.search.connect(lambda: setattr(self, 'state', search.text != ''))
