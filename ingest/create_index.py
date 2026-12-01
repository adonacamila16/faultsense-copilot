from azure.core.credentials import AzureKeyCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SimpleField, SearchableField, SearchField, SearchFieldDataType,
    VectorSearch, HnswAlgorithmConfiguration, HnswParameters, VectorSearchProfile,
    SemanticConfiguration, SemanticPrioritizedFields, SemanticField, SemanticSearch)
from app.config import settings as s

DIM = 512
client = SearchIndexClient(s.search_endpoint, AzureKeyCredential(s.search_key))

fields = [
    SimpleField(name="id", type=SearchFieldDataType.String, key=True),
    SearchableField(name="content", type=SearchFieldDataType.String),
    SearchableField(name="source", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SimpleField(name="page", type=SearchFieldDataType.Int32, filterable=True),
    SimpleField(name="vendor", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SimpleField(name="equipment_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SimpleField(name="doc_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SearchField(name="vector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True, vector_search_dimensions=DIM,
                vector_search_profile_name="vec-profile",
                stored=False),   # remove this line if your SDK version rejects it
]

vector_search = VectorSearch(
    algorithms=[HnswAlgorithmConfiguration(
        name="hnsw", parameters=HnswParameters(m=4, ef_construction=400, ef_search=500, metric="cosine"))],
    profiles=[VectorSearchProfile(name="vec-profile", algorithm_configuration_name="hnsw")])

semantic = SemanticSearch(configurations=[SemanticConfiguration(
    name="sem-config",
    prioritized_fields=SemanticPrioritizedFields(
        title_field=SemanticField(field_name="source"),
        content_fields=[SemanticField(field_name="content")]))])

if s.search_index in [i for i in client.list_index_names()]:
    client.delete_index(s.search_index)
client.create_index(SearchIndex(name=s.search_index, fields=fields,
                                vector_search=vector_search, semantic_search=semantic))
print("index created:", s.search_index)