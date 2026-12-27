import pytest

from OSMPythonTools.api import Api, ApiResult
from OSMPythonTools.element import Element
from OSMPythonTools.nominatim import NominatimResult

@pytest.mark.parametrize(('type', 'id'), [('node', 42467507), ('way', 731168237), ('relation', 175905)])
def test_elementCreate(type, id):
  ns = []
  # lower
  ns.append(Element.fromId(type + '/' + str(id)))
  ns.append(Element.fromId(type + ' / ' + str(id)))
  ns.append(Element.fromId(type[0] + '/' + str(id)))
  ns.append(Element.fromId(type[0] + ' / ' + str(id)))
  ns.append(Element.fromId(type + '  ' + str(id)))
  ns.append(Element.fromId(type + ' ' + str(id)))
  ns.append(Element.fromId(type + str(id)))
  ns.append(Element.fromId(type[0] + ' ' + str(id)))
  ns.append(Element.fromId(type[0] + str(id)))
  # upper
  type = type.upper()
  ns.append(Element.fromId(type + '/' + str(id)))
  ns.append(Element.fromId(type + ' / ' + str(id)))
  ns.append(Element.fromId(type[0] + '/' + str(id)))
  ns.append(Element.fromId(type[0] + ' / ' + str(id)))
  ns.append(Element.fromId(type + '  ' + str(id)))
  ns.append(Element.fromId(type + ' ' + str(id)))
  ns.append(Element.fromId(type + str(id)))
  ns.append(Element.fromId(type[0] + ' ' + str(id)))
  ns.append(Element.fromId(type[0] + str(id)))
  # objects
  ns.append(Element.fromId(ns[0]))
  ns.append(Element.fromId(NominatimResult({'osm_type': type.lower(), 'osm_id': id}, '', None)))
  for n in ns:
    assert ns[0].type() == n.type()
    assert ns[0].id() == n.id()
    assert ns[0].typeId() == n.typeId()
    assert ns[0].typeIdShort() == n.typeIdShort()
    assert ns[0].areaId() == n.areaId()

@pytest.mark.parametrize('shallow', [False, True])
def test_relation_member_queries(monkeypatch, shallow):
  relation = Element(json={'type': 'relation', 'id': 42, 'members': [
    {'type': 'node', 'ref': 1, 'role': 'stop'},
    {'type': 'way', 'ref': 2, 'role': ''},
    {'type': 'relation', 'ref': 3, 'role': ''},
  ]})
  responses = {
    'node/1': '<osm><node id="1" lat="12.5" lon="11.5"/></osm>',
    'way/2/full': '<osm><way id="2"/></osm>',
    'relation/3/full': '<osm><relation id="3"/></osm>',
  }
  requests = []

  def query(self, path, shallow=False):
    requests.append((path, bool(shallow)))
    return ApiResult(shallow or responses[path], path, {}, shallow=shallow)

  monkeypatch.setattr(Api, 'query', query)
  members = relation.members(shallow=shallow)
  assert requests == [('node/1', shallow), ('way/2/full', shallow), ('relation/3/full', shallow)]
  assert [m.id() for m in members] == [1, 2, 3]
  assert members[0].lat() == 12.5
  if shallow:
    assert requests[-1] == ('node/1', False)
