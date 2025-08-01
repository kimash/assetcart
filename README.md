# ftrack Asset Cart

## Description
This is a shopping cart UI that I created for searching and selecting assets in ftrack. It is intended as sample code and not as a finished product.

## Requirements
- PySide (compatible with PySide2, and probably PySide6 but not tested with it)
- Qt
- [Qt.py](https://github.com/mottosso/Qt.py)
- [ftrack_api](https://github.com/ftrackhq/ftrack-python)

## Environment Variables and Other Assumptions
- `PROJECT_STORAGE_PATH`: Points to disk location for project folders.
- `LOCAL_SITE`: Points to current site name.
- `FTRACK_SERVER`: Points to ftrack server url.
- `FTRACK_API_KEY`: Points to ftrack API key.
- `FTRACK_API_USER`: Points to ftrack username.
- Assumes that a `sites` custom attribute has been defined in ftrack instance.
- Assumes that all ftrack projects have an `Asset builds` sequence.
