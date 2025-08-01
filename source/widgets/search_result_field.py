"""Module for job search field widget."""

import re

from Qt import QtWidgets, QtCore


class SearchResultField(QtWidgets.QLineEdit):
    """Custom line edit for search queries and completions.
    
    Signals:
        search_requested (<QtCore.Signal>[str]): Signal requesting a search for matching data to fill completer.
        result_selected (<QtCore.Signal>[str]): Signal indicating that user has selected a result from completer.

    """

    MIN_SEARCH_CHARS = 3

    search_requested = QtCore.Signal(str)
    result_selected = QtCore.Signal(str)

    def __init__(self, parent=None):
        super(SearchResultField, self).__init__(parent)
        self.setMinimumWidth(300)

        self._last_search = ''

        completer = QtWidgets.QCompleter(self)
        completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        completer.setCompletionMode(QtWidgets.QCompleter.PopupCompletion)
        self.setCompleter(completer)

        self.textEdited.connect(self.request_search)
        completer.activated.connect(self.send_result_selected)
    
    def focusInEvent(self, event):
        """Reimplementation of built-in function that reconnects completer activated signal after returning to focus.
        
        Args:
            event (<QtCore.QEvent>): Event indicating that this widget is now in focus.

        """
        super(SearchResultField, self).focusInEvent(event)
        # There is a Qt bug that disconnects this signal whenever the widget loses focus.
        self.completer().activated.connect(self.send_result_selected)
    
    def send_result_selected(self, result):
        """Emit result_selected signal.
        
        Args:
            result (str): Query result selected by user.
            
        """
        self.result_selected.emit(result)

    def update_completer(self, data):
        """Update completion model in response to new data.

        Args:
            data (tuple[str]): Data to add to completer.

        """
        list_model = QtCore.QStringListModel(data)
        self.completer().setModel(list_model)
        self.completer().setCompletionPrefix(self.text())
        self.completer().complete()

    def request_search(self, search_term):
        """Request new search if search term meets criteria.

        Args:
            search_term (str): Search string for query.

        """
        # Don't initiate search if the search term is too short.
        if len(search_term) < self.MIN_SEARCH_CHARS:
            return

        # Only request search if we know results won't be included in previous search.
        if not self._last_search or not re.match(r'{}\w'.format(self._last_search), search_term):
            self.search_requested.emit(search_term)
        self._last_search = search_term
