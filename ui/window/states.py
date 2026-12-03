from model.datamodel import Datamodel
from ui.abstract_action import AbstractStateManager


class DatamodelDirty(AbstractStateManager):
    def __init__(self):
        super().__init__()
        datamodel = Datamodel.instance
        self._state = datamodel.dirty
        fn = lambda b: setattr(self, 'state', datamodel.dirty)
        for datastore in datamodel.datastores:
            datastore.collector.dirty_state.connect(fn)
            datastore.collector.changed.connect(fn)
