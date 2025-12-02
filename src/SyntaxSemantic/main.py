from lexer import *
from grammar_parser import get_parser, get_symtable
from semantic import SemanticAnalyzer

def main():
    with open("code.txt", 'r') as code_file:
        code = code_file.read()

    lexer = get_lexer()
    tokenize(code,lexer)
    print("-------------------------------------------------------------------------------")
    parser = get_parser()
    ast = parser.parse(code, debug=False)
    import pprint
    pprint.pprint(ast)
    print("-------------------------------------------------------------------------------")
    semantic_analyzer = SemanticAnalyzer(get_symtable())
    semantic_analyzer.visit(ast)

if __name__ == '__main__':
    main()