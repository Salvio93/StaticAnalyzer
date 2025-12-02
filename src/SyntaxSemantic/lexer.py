import re
import ply.lex as lex

#LEXICAL ANALYZER

reserved = {
    'if' : 'IF',
    'else' : 'ELSE',
    'while' : 'WHILE',
    'return' : 'RETURN',
    'function' : 'FUNCTION',
    'main' : 'MAIN',
    
    'true' : 'TRUE',
    'false' : 'FALSE',

    'new': 'NEW',  
    'Array': 'ARRAY' ,
    'call' : 'CALL'
    }
tokens = [
    'NUMBER',
    'IDENTIFIER',
    'LETTER',
    'DIGIT',

    'PLUS',
    'MINUS',
    'MULTIPLY',
    'DIVIDE',
    'LT',           # <
    'GT',           # >
    'LTE',          # <=
    'GTE',          # >=
    'DOUBLEEQUAL',  # ==
    'NE',           # !=
    'AND',
    'OR',
    'EQUAL',

    'LPAREN',
    'RPAREN',
    'LBRACE',
    'RBRACE',
    'SEMICOLON',
    'COMMA',

    'LBRACKET',
    'RBRACKET'

    
]+ list(reserved.values())

# Regular expression rules 

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)    
    return t

t_LETTER  = r'([_A-Za-z])'
t_DIGIT = r'([0-9])'

def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'  
    t.type = reserved.get(t.value, 'IDENTIFIER')  # Check if the identifier is a reserved word
    return t



t_PLUS    = r'\+'
t_MINUS   = r'-'
t_MULTIPLY   = r'\*'
t_DIVIDE  = r'/'
t_LT = r'<'
t_GT   =  r'>'
t_LTE  = r'<='
t_GTE =  r'>='
t_DOUBLEEQUAL=  r'=='
t_NE =  r'!='
t_AND = r'\&'
t_OR = r'\|'
t_EQUAL = r'='


t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_LBRACE  = r'\{'
t_RBRACE  = r'\}'
t_SEMICOLON = r';'
t_COMMA = r',' #pour param


t_LBRACKET = r'\['
t_RBRACKET = r'\]'


# Define a rule so we can track line numbers
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# A string containing ignored characters (spaces and tabs)
t_ignore  = ' \t'

# Error handling rule
def t_error(t):
    print("Illegal character '%s'" % t.value[0])
    t.lexer.skip(1)



def get_lexer():
    return lex.lex()

def tokenize(data, lexer):

    # Give the lexer some input
    lexer.input(data)

    lexer_output = []

    # Tokenize
    while True:
        tok = lexer.token()
        if not tok: 
            break      # No more input
        lexer_output.append(tok)
        print(tok)

    return lexer_output
