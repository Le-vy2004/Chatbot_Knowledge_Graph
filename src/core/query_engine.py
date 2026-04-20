"""
Query Engine Module
Converts NLP understanding to SPARQL queries and executes them on KG
"""

import logging
from typing import List, Dict, Optional, Tuple
from rdflib import URIRef, Namespace
from .config import KG_NAMESPACE
from .logger_setup import setup_logger

logger = setup_logger(__name__)


class QueryEngine:
    """Generates and executes SPARQL queries on Knowledge Graph"""

    def __init__(self, kg_builder):
        self.kg = kg_builder.get_graph()
        self.EX = Namespace(KG_NAMESPACE)
        logger.info("Query Engine initialized")

    def build_sparql_query(self, intent: str, entity_uri: Optional[URIRef] = None) -> Optional[str]:
        if not intent or not entity_uri:
            logger.warning(f"Cannot build query: intent={intent}, entity={entity_uri}")
            return None

        sparql_templates = {
            "foundedBy": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:foundedBy ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "year": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?start_year ?end_year WHERE {{
                    OPTIONAL {{ <{entity_uri}> ex:year ?answer }}
                    OPTIONAL {{ <{entity_uri}> ex:start_year ?start_year }}
                    OPTIONAL {{ <{entity_uri}> ex:end_year ?end_year }}
                }}
            """,
            "famousFor": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer WHERE {{
                    <{entity_uri}> ex:famousFor ?answer .
                }}
            """,
            "participatedIn": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?battle ?battleName WHERE {{
                    <{entity_uri}> ex:participatedIn ?battle .
                    ?battle ex:name ?battleName .
                }}
            """,
            "battles": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?battle ?battleName ?year WHERE {{
                    {{
                        <{entity_uri}> ex:participatedIn ?battle .
                    }} UNION {{
                        ?battle ex:ledBy <{entity_uri}> .
                    }}
                    ?battle ex:name ?battleName .
                    OPTIONAL {{ ?battle ex:year ?year }}
                }}
            """,
            "foughtIn": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?battle ?battleName ?result WHERE {{
                    {{
                        <{entity_uri}> ex:participatedIn ?battle .
                    }} UNION {{
                        ?battle ex:ledBy <{entity_uri}> .
                    }}
                    ?battle ex:name ?battleName .
                    OPTIONAL {{ ?battle ex:result ?result }}
                }}
            """,
            "ledBy": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:ledBy ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "against": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:against ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "capital": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer WHERE {{
                    <{entity_uri}> ex:capital ?answer .
                }}
            """,
            "title": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer WHERE {{
                    <{entity_uri}> ex:title ?answer .
                }}
            """,
            "brother_of": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:brother_of ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "son_of": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:son_of ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "successor_of": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer ?answerName WHERE {{
                    <{entity_uri}> ex:successor_of ?answer .
                    OPTIONAL {{ ?answer ex:name ?answerName }}
                }}
            """,
            "author": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer WHERE {{
                    <{entity_uri}> ex:author ?answer .
                }}
            """,
            "summary": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?answer WHERE {{
                    <{entity_uri}> ex:summary ?answer .
                }}
            """,
            "duration": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?literal ?description ?days ?nights WHERE {{
                    OPTIONAL {{ <{entity_uri}> ex:duration_literal ?literal }}
                    OPTIONAL {{ <{entity_uri}> ex:description ?description }}
                    OPTIONAL {{ <{entity_uri}> ex:duration_days ?days }}
                    OPTIONAL {{ <{entity_uri}> ex:duration_nights ?nights }}
                }}
            """,
            "duration_days": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?days ?literal WHERE {{
                    <{entity_uri}> ex:duration_days ?days .
                    OPTIONAL {{ <{entity_uri}> ex:duration_literal ?literal }}
                }}
            """,
            "duration_nights": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?nights WHERE {{
                    <{entity_uri}> ex:duration_nights ?nights .
                }}
            """,
            "location": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?location ?region WHERE {{
                    <{entity_uri}> ex:location ?location .
                    OPTIONAL {{ <{entity_uri}> ex:location_region ?region }}
                }}
            """,
            "start_date": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?start_date ?start_month ?start_day ?end_date WHERE {{
                    <{entity_uri}> ex:start_date ?start_date .
                    OPTIONAL {{ <{entity_uri}> ex:start_month ?start_month }}
                    OPTIONAL {{ <{entity_uri}> ex:start_day ?start_day }}
                    OPTIONAL {{ <{entity_uri}> ex:end_date ?end_date }}
                }}
            """,
            "description": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?description ?famousFor ?result WHERE {{
                    <{entity_uri}> ex:description ?description .
                    OPTIONAL {{ <{entity_uri}> ex:famous_for ?famousFor }}
                    OPTIONAL {{ <{entity_uri}> ex:result ?result }}
                }}
            """,
            "who": f"""
                PREFIX ex: <{KG_NAMESPACE}>
                SELECT ?name ?famousFor ?era ?description ?birth_name ?title WHERE {{
                    OPTIONAL {{ <{entity_uri}> ex:name ?name }}
                    OPTIONAL {{ <{entity_uri}> ex:famousFor ?famousFor }}
                    OPTIONAL {{ <{entity_uri}> ex:era ?era }}
                    OPTIONAL {{ <{entity_uri}> ex:description ?description }}
                    OPTIONAL {{ <{entity_uri}> ex:birth_name ?birth_name }}
                    OPTIONAL {{ <{entity_uri}> ex:title ?title }}
                }}
            """,
        }

        query = sparql_templates.get(intent)
        if query:
            logger.debug(f"Built SPARQL for intent '{intent}'")
        return query

    def execute_query(self, sparql_query: str) -> List[str]:
        if not sparql_query:
            logger.warning("Empty SPARQL query")
            return ["Không tìm thấy thông tin."]

        try:
            results = self.kg.query(sparql_query)
            extracted = []
            
            # Check if this is a "who" query (SELECT ?name ?famousFor ?era ?description ?birth_name ?title)
            is_who_query = "?birth_name" in sparql_query or ("?name" in sparql_query and "?famousFor" in sparql_query and "?era" in sparql_query)

            for row in results:
                # Collect all values from all columns
                row_values = []
                year_values = []
                birth_name_values = []
                
                # For "who" queries, get variable names to identify which column is which
                if is_who_query:
                    # Expected order: ?name, ?famousFor, ?era, ?description, ?birth_name, ?title
                    var_names = ["name", "famousFor", "era", "description", "birth_name", "title"]
                
                for i, value_obj in enumerate(row):
                    if value_obj:
                        value = str(value_obj)
                        # Clean up namespace URIs
                        value = value.replace(KG_NAMESPACE, "")
                        value = value.replace("http://example.org/vn_history/", "")
                        
                        if value and value.strip():
                            value = value.strip()
                            row_values.append(value)
                            
                            # Track birth_name specifically for "who" queries
                            if is_who_query and i == 4:  # birth_name is 5th column (index 4)
                                birth_name_values.append(value)
                            
                            # Check if this looks like a year (4-digit number)
                            if value.isdigit() and len(value) == 4:
                                year_values.append(value)
                
                # Special case: if we have exactly 2 year values, combine them as a range
                if len(year_values) == 2 and year_values[0] != year_values[1]:
                    combined = f"{year_values[0]}-{year_values[1]}"
                    if combined not in extracted:
                        extracted.append(combined)
                    continue
                
                # If we have results from this row, add them
                if row_values:
                    # For "who" queries, prioritize extracting birth_name
                    if is_who_query and birth_name_values:
                        for birth_name in birth_name_values:
                            if birth_name not in extracted:
                                extracted.append(birth_name)
                        # Also add other key values
                        for idx, val in enumerate(row_values):
                            if idx != 4:  # Skip the birth_name we already added
                                if any(char in str(val) for char in ['tướng', 'vua', 'hoàng', 'anh hùng', 'lãnh đạo', 'Độc lập']):
                                    if val not in extracted:
                                        extracted.append(val)
                    else:
                        # Original logic for non-"who" queries
                        # PRIORITY: Prefer formatted values like "56 ngày 56 đêm" (contains Vietnamese text)
                        # These are typically longer and more descriptive
                        formatted_values = [v for v in row_values if any(vn_char in v for vn_char in ['ngày', 'đêm', 'năm', 'tháng', 'tướng', 'vua'])]
                        
                        if formatted_values:
                            # Use the longest formatted value
                            best_value = max(formatted_values, key=len)
                        else:
                            # Fallback: use longest value overall (skip pure year values to let them be combined)
                            non_year_values = [v for v in row_values if not (v.isdigit() and len(v) == 4)]
                            if non_year_values:
                                best_value = max(non_year_values, key=len)
                            elif row_values:
                                best_value = row_values[0]
                            else:
                                best_value = None
                        
                        if best_value and best_value not in extracted:  # Avoid duplicates
                            extracted.append(best_value)

            logger.debug(f"Query returned {len(extracted)} results: {extracted}")
            return extracted if extracted else ["Không tìm thấy thông tin."]

        except Exception as e:
            logger.error(f"SPARQL execution error: {e}")
            return ["Lỗi xử lý truy vấn."]

    def find_entity_uri(self, entity_name: str) -> Optional[URIRef]:
        # Try to find entity by different name properties
        
        # Try 1: Search by exact name
        query1 = f"""
        PREFIX ex: <{KG_NAMESPACE}>
        SELECT ?entity WHERE {{
            ?entity ex:name ?name .
            FILTER(CONTAINS(LCASE(STR(?name)), LCASE("{entity_name}")))
        }}
        LIMIT 1
        """
        
        try:
            results = list(self.kg.query(query1))
            if results:
                entity_uri = results[0][0]
                logger.debug(f"Found entity URI for '{entity_name}': {entity_uri}")
                return entity_uri
        except Exception as e:
            logger.debug(f"Query 1 (name) failed: {e}")
        
        # Try 2: Search by alternate name
        query2 = f"""
        PREFIX ex: <{KG_NAMESPACE}>
        SELECT ?entity WHERE {{
            ?entity ex:name_alt ?name_alt .
            FILTER(CONTAINS(LCASE(STR(?name_alt)), LCASE("{entity_name}")))
        }}
        LIMIT 1
        """
        
        try:
            results = list(self.kg.query(query2))
            if results:
                entity_uri = results[0][0]
                logger.debug(f"Found entity URI by name_alt for '{entity_name}': {entity_uri}")
                return entity_uri
        except Exception as e:
            logger.debug(f"Query 2 (name_alt) failed: {e}")
        
        # Try 3: Search by alternate name 2
        query3 = f"""
        PREFIX ex: <{KG_NAMESPACE}>
        SELECT ?entity WHERE {{
            ?entity ex:name_alt2 ?name_alt2 .
            FILTER(CONTAINS(LCASE(STR(?name_alt2)), LCASE("{entity_name}")))
        }}
        LIMIT 1
        """
        
        try:
            results = list(self.kg.query(query3))
            if results:
                entity_uri = results[0][0]
                logger.debug(f"Found entity URI by name_alt2 for '{entity_name}': {entity_uri}")
                return entity_uri
        except Exception as e:
            logger.debug(f"Query 3 (name_alt2) failed: {e}")
        
        logger.warning(f"Could not find entity URI for '{entity_name}'")
        return None

    def find_all_entities_of_type(self, entity_type: str) -> List[Tuple[URIRef, str]]:
        query = f"""
        PREFIX ex: <{KG_NAMESPACE}>
        SELECT ?entity ?name WHERE {{
            ?entity a ex:{entity_type} .
            ?entity ex:name ?name .
        }}
        """

        try:
            results = self.kg.query(query)
            entities = [(row[0], str(row[1])) for row in results]
            logger.debug(f"Found {len(entities)} entities of type {entity_type}")
            return entities
        except Exception as e:
            logger.warning(f"Error finding entities of type {entity_type}: {e}")
            return []

    def multi_hop_query(self, start_entity_uri: URIRef, relations: List[str], max_hops: int = 2) -> List[Dict]:
        results = []
        try:
            if relations:
                query = self.build_sparql_query(relations[0], start_entity_uri)
                hop_results = self.execute_query(query)
                results.append({
                    "hop": 1,
                    "relation": relations[0],
                    "results": hop_results
                })
            logger.info(f"Multi-hop query completed with {len(results)} hops")
        except Exception as e:
            logger.error(f"Multi-hop query error: {e}")

        return results

    def __repr__(self) -> str:
        return f"QueryEngine()"
