"""Workers for running ftrack API operations on separate threads."""
import os
import re
import operator
import logging
import collections

import ftrack_api
import requests
from Qt import QtCore

from . import constants

requests.packages.urllib3.disable_warnings()

LOG = logging.getLogger(__name__)


class QueryWorker(QtCore.QObject):
    """Worker class to run API query operations for UI.

    Signals:
        projects_returned (<QtCore.Signal>): signal to emit when projects have been retrieved
        local_projects_returned (<QtCore.Signal>): signal to emit when local projects have been retrieved
        sites_returned (<QtCore.Signal>): signal to emit when project sites have been retrieved
        sequences_returned (<QtCore.Signal>): signal to emit when sequences have been retrieved
        shots_returned (<QtCore.Signal>): signal to emit when shots/builds have been retrieved
        assets_returned (<QtCore.Signal>): signal to emit when assets have been retrieved
        filters_returned (<QtCore.Signal>): signal to emit when filters have been collected
        dependencies_returned (<QtCore.Signal>): signal to emit when dependent assets have been retrieved

    """

    projects_returned = QtCore.Signal(object)
    local_projects_returned = QtCore.Signal(object)
    sites_returned = QtCore.Signal(list)
    sequences_returned = QtCore.Signal(object)
    shots_returned = QtCore.Signal(object)
    assets_returned = QtCore.Signal(object)
    filters_returned = QtCore.Signal(object)
    dependencies_returned = QtCore.Signal(object)

    def __init__(self, parent=None):
        """Init QueryWorker class.
        
        Args:
            parent (<QtCore.QObject>): Qt parent object.

        """
        super(QueryWorker, self).__init__(parent)
        
        # Environment variables FTRACK_SERVER, FTRACK_API_KEY, and FTRACK_API_USER must be set.
        self.session = ftrack_api.Session()

    @QtCore.Slot(str)
    def search_projects(self, search_term):
        """Query for ftrack projects with provided search term and emit signal containing results.

        Args:
            search_term (str): Search term to use for project name query.

        """
        LOG.debug('Searching for projects: {}'.format(search_term))
        project_names = self._search_projects(search_term)
        self.projects_returned.emit(project_names)

    def _search_projects(self, search_term):
        """Query for ftrack projects with provided search term.

        Args:
            search_term (str): Search term to use for project name query.

        Returns:
            list[str]: List of project names returned by query. 

        """
        projects = self.session.query('select full_name from Project where full_name like "{}%"'.format(search_term)).all()
        return sorted((p['name'] for p in projects))

    @QtCore.Slot(str)
    def search_local_projects(self, search_term):
        """Query for ftrack projects that reside on local disk and emit signal containing results.

        Args:
            search_term (str): Search term to use for project name query.

        """
        LOG.debug('Searching for local projects: {}'.format(search_term))
        project_names = self._search_projects(search_term)
       
        local_project_names = []
        for project_name in project_names:
            if project_name == '':
                continue

            if os.path.isdir(os.path.join(os.getenv('PROJECT_STORAGE_PATH', ''), project_name)):
                local_project_names.append(project_name)
        
        self.local_projects_returned.emit(local_project_names)

    @QtCore.Slot(str)
    def get_project_sites(self, project_name):
        """Get sites for a given project.
        
        Args:
            project_name: Name of ftrack project to retrieve sites from.

        """
        project = self.session.query('Project where full_name is "{0}"'.format(project_name)).first()
        # Assumes that "sites" custom attribute has been configured in ftrack.
        sites = project.get('custom_attributes', {}).get('sites', [])
        self.sites_returned.emit(sites)
    
    @QtCore.Slot(str)
    def get_sequences(self, project_name):
        """Retrieve sequence names and ids associated with project and emit signal containing retrieved data.

        Args:
            project_name (str): Name of ftrack project to retrieve sequence names and ids from.

        """
        LOG.debug('Getting sequences - project: {}'.format(project_name))
        sequences = self.session.query('select id, name from TypedContext where parent.name is "{}" '
                                           'and object_type.name in ("Folder", "Sequence")'.format(project_name)).all()
        sequences = sorted(sequences, key=operator.itemgetter('name'))
        sequence_data = tuple((s['name'], s['id']) for s in sequences)
        self.sequences_returned.emit(sequence_data)

    @QtCore.Slot(str, str)
    def get_shots(self, sequence_name, sequence_id):
        """Retrieve shot/build names associated with ftrack sequence and emit signal containing retrieved data.

        Args:
            sequence_name (str): Name of sequence.
            sequence_id (str): Id of sequence.

        """
        LOG.debug('Getting shots - sequence: {} | {}'.format(sequence_name, sequence_id))
        if sequence_name == constants.ASSET_BUILDS_SEQUENCE:
            shot_type = 'AssetBuild'
        else:
            shot_type = 'Shot'

        shots = self.session.query('select id, name from {} where parent.id is "{}"'.format(
            shot_type, sequence_id)).all()
        shots = sorted(shots, key=operator.itemgetter('name'))
        shot_data = tuple((s['name'], s['id']) for s in shots)
        self.shots_returned.emit(shot_data)

    @QtCore.Slot(str)
    def get_assets(self, shot_id):
        """Retrieve assets/versions associated with shot and emit signal containing retrieved data.

        Args:
            shot_id (str): Id of shot or asset build to retrieve assets from.

        """
        LOG.debug('Getting assets - shot id: {}'.format(shot_id))
        query = 'select id, name, type.name, versions from Asset where parent.id is "{}"'.format(shot_id)
        assets = self.session.query(query).all()

        data = collections.defaultdict(list)

        for asset in assets:
            type_name = asset['type']['name']
            # ignore recipe asset types for now - different copy process required
            if re.search(r'[R|r]ecipe', type_name):
                continue

            versions = asset['versions']
            # prevent NOT_SET version numbers
            self.session.populate(list(versions), 'version')
            if not versions:
                # don't include asset if there are no versions to copy
                continue

            asset_data = {'id': asset.get('id', ''),
                          'name': asset.get('name', ''),
                          'versions': [(v['version'], v['id']) for v in versions]}

            data[type_name].append(asset_data)

        self.filters_returned.emit(sorted(data.keys()))
        self.assets_returned.emit(data)

    @QtCore.Slot(object, bool)
    def get_dependencies(self, version_ids, use_latest):
        """Retrieve dependent assets/versions and emit signal containing retrieved data.

        Args:
            version_ids (list[str]): List of version ids to retrieve dependencies for.
            use_latest (bool): If True, get latest version of dependent asset instead of the original one.

        """
        LOG.debug('Getting dependencies...')
        collected_versions = set()

        for version_id in version_ids:
            version = self.session.get('AssetVersion', version_id)
            self._collect_dependencies(version, collected_versions, use_latest)

        asset_data = collections.defaultdict(lambda: {'versions': []})

        for collected_version in collected_versions:
            version_info = (collected_version['version'], collected_version['id'])

            asset_id = collected_version['asset_id']
            asset_data[asset_id]['versions'].append(version_info)

            # We only need to query these items once.
            if len(asset_data[asset_id]['versions']) == 1:
                asset = collected_version['asset']
                asset_data[asset_id]['name'] = asset['name']
                asset_data[asset_id]['id'] = asset_id
                asset_data[asset_id]['type'] = asset['type']['name']

                parents = [parent['name'] for parent in collected_version['link'][:-1]]
                asset_data[asset_id]['parents'] = parents
            
        self.dependencies_returned.emit(list(asset_data.values()))

    @staticmethod
    def _collect_dependencies(version, collected_versions, use_latest):
        """Recursively collect dependencies for a given asset version.
        
        Args:
            version (ftrack_api.AssetVersion): Asset version to start from.
            collected_versions (set): Set of asset versions to add version to.
            use_latest (bool): If True, collect only the latest version of dependent asset instead of original.

        """
        dep_versions = version['uses_versions']

        for dep_version in dep_versions:
            if use_latest:
                asset = dep_version['asset']
                try:
                    dep_version = asset['versions'][-1]
                except IndexError:
                    return
            collected_versions.add(dep_version)
            QueryWorker._collect_dependencies(dep_version, collected_versions, use_latest)
