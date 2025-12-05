from pathlib import Path
from lark import Lark, UnexpectedInput, UnexpectedToken, UnexpectedCharacters, UnexpectedEOF

class ValidationError(Exception):
    def __init__(self, message, line=None, column=None):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(self.message)

def load_grammar(grammar_file):
    """Load grammar from file"""
    grammar_path = Path(__file__).parent / grammar_file
    with open(grammar_path, 'r') as f:
        return f.read()

# Initialize parsers
json_parser = Lark(
    load_grammar('json_grammar.lark'),
    parser='lalr',
    start='value',
    maybe_placeholders=False
)

xml_parser = Lark(
    load_grammar('xml_grammar.lark'),
    parser='lalr',
    start='element',
    maybe_placeholders=False
)

def validate_json(data: str) -> dict:
    """Validate JSON data against the grammar"""
    try:
        json_parser.parse(data)
        return {
            "status": "VALID ✅",
            "message": "Valid JSON structure.",
            "valid": True
        }
    except UnexpectedInput as e:
        if isinstance(e, UnexpectedToken):
            return {
                "status": "INVALID ❌",
                "error": f"Unexpected token '{e.token}' at line {e.line}, column {e.column}",
                "line": e.line,
                "column": e.column,
                "valid": False
            }
        elif isinstance(e, UnexpectedCharacters):
            return {
                "status": "INVALID ❌",
                "error": f"Unexpected character at line {e.line}, column {e.column}",
                "line": e.line,
                "column": e.column,
                "valid": False
            }
        elif isinstance(e, UnexpectedEOF):
            return {
                "status": "INVALID ❌",
                "error": "Unexpected end of input",
                "valid": False
            }
        return {
            "status": "INVALID ❌",
            "error": str(e),
            "valid": False
        }

def validate_xml(data: str) -> dict:
    """Validate XML data against the grammar"""
    try:
        xml_parser.parse(data)
        return {
            "status": "VALID ✅",
            "message": "Valid XML structure.",
            "valid": True
        }
    except UnexpectedInput as e:
        if isinstance(e, UnexpectedToken):
            return {
                "status": "INVALID ❌",
                "error": f"Unexpected token '{e.token}' at line {e.line}, column {e.column}",
                "line": e.line,
                "column": e.column,
                "valid": False
            }
        elif isinstance(e, UnexpectedCharacters):
            return {
                "status": "INVALID ❌",
                "error": f"Unexpected character at line {e.line}, column {e.column}",
                "line": e.line,
                "column": e.column,
                "valid": False
            }
        elif isinstance(e, UnexpectedEOF):
            return {
                "status": "INVALID ❌",
                "error": "Unexpected end of input",
                "valid": False
            }
        return {
            "status": "INVALID ❌",
            "error": str(e),
            "valid": False
        }
