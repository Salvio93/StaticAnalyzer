from SyntaxSemantic.lexer import *
from SyntaxSemantic.grammar_parser import get_parser
from SyntaxSemantic.symbol_table import *
from SyntaxSemantic.semantic import SemanticAnalyzer
from AbstractAnalysis.worklist_visitor import WorklistVisitor
import sys, os

# Disable
def blockPrint():
    sys.stdout = open(os.devnull, 'w')

# Restore
def enablePrint():
    sys.stdout = sys.__stdout__


def main():
    with open("code.txt", 'r') as code_file:
        code = code_file.read()
    blockPrint()
    lexer = get_lexer()
    tokenize(code,lexer)
    parser = get_parser()
    enablePrint()

    ast = parser.parse(code, debug=False)
    import pprint
    pprint.pprint(ast)
    
    blockPrint()
    worklist = WorklistVisitor()
    worklist.visit(ast)
    enablePrint()
    worklist.warnings.print_warnings()
    blockPrint()
    
    semantic_analyzer = SemanticAnalyzer(SymbolTable())
    semantic_analyzer.visit(ast)
    

if __name__ == '__main__':
    main()