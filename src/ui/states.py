from PySide6.QtCore import QObject, Signal


class AbstractStateManager(QObject):
    state_changed = Signal(bool)

    def __init__(self):
        super().__init__()
        self._state = False

    def __bool__(self) -> bool:
        return self.state

    @property
    def state(self) -> bool:
        return self._state

    @state.setter
    def state(self, state: bool) -> None:
        if self._state != state:
            self._state = state
            self.state_changed.emit(state)


class Not(AbstractStateManager):
    def __init__(self, target: AbstractStateManager):
        super().__init__()
        self.state = not target
        target.state_changed.connect(lambda b: setattr(self, 'state', not b))


class And(AbstractStateManager):
    def __init__(self, states: list[AbstractStateManager]):
        super().__init__()
        self._states = states
        self.state = self._get_state()
        for state in self._states:
            state.state_changed.connect(lambda: setattr(self, 'state', self._get_state()))

    def _get_state(self) -> bool:
        for state in self._states:
            if not state.state:
                return False
        return True


class Or(AbstractStateManager):
    def __init__(self, states: list[AbstractStateManager]):
        super().__init__()
        self._states = states
        self.state = self._get_state()
        for state in self._states:
            state.state_changed.connect(lambda: setattr(self, 'state', self._get_state()))

    def _get_state(self) -> bool:
        for state in self._states:
            if state.state:
                return True
        return False
