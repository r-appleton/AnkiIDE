from model.datamodel import Datamodel
from ui.abstract_action import AbstractStateManager


class DatamodelDirty(AbstractStateManager):
    def __init__(self):
        super().__init__()
        datamodel = Datamodel.instance
        self._state = datamodel.dirty
        # TBD: in Changes screen selecting deleted css does not show this as True (state not reset on select?)
        # TBD: check this state when reverting parameterised template
        # noinspection PyUnresolvedReferences
        datamodel.collection.collector.dirty_state.connect(lambda b: setattr(self, 'state', datamodel.dirty))
        # noinspection PyUnresolvedReferences
        datamodel.includes.collector.dirty_state.connect(lambda b: setattr(self, 'state', datamodel.dirty))
        # noinspection PyUnresolvedReferences
        datamodel.parameterised.collector.dirty_state.connect(lambda b: setattr(self, 'state', datamodel.dirty))
        # noinspection PyUnresolvedReferences
        datamodel.stylesheets.collector.dirty_state.connect(lambda b: setattr(self, 'state', datamodel.dirty))
        # noinspection PyUnresolvedReferences
        datamodel.scripts.collector.dirty_state.connect(lambda b: setattr(self, 'state', datamodel.dirty))
