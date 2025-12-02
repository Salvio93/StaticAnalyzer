import ply.yacc as yacc
# Get the token map from the lexer
from .lexer import tokens





DEBUG = True

# Grammar rules


def p_program(p):
    '''program : main '''
    p[0] = ('program', p[1])

def p_main(p):
    '''main : FUNCTION MAIN LPAREN RPAREN LBRACE stmtList RBRACE functionList'''
    p[0] = ('main', p[6],p[8])

def p_functionList(p):
    '''functionList : function
                    | function functionList
                    | empty
               '''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[2]

def p_function(p):
    '''function : FUNCTION IDENTIFIER LPAREN paramList RPAREN LBRACE stmtList RBRACE'''   
    

    p[0] = ('function', p[2], p[4], p[7])  



def p_paramList(p):
    '''paramList : param
                 | param COMMA paramList
                 | empty'''
    if len(p) == 2 and p[1] is not None:  # Single parameter
        p[0] = [p[1]]
    elif len(p) > 2:  # Multiple parameters
        p[0] = [p[1]] + p[3]
    else:  # No parameters
        p[0] = []

def p_param(p):
    '''param : IDENTIFIER
             | NUMBER'''
    p[0] = ('variable', p[1])  # Wrap the parameter in a tuple

def p_stmtList(p):
    '''stmtList : stmt
                | stmt stmtList'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[2]

def p_stmt(p):
    '''stmt : assign_to_val
            | assign_to_func_call
            | array_create
            | array_assign'''
    p[0] =  p[1]


def p_stmt_assign_to_val(p):
    '''assign_to_val : IDENTIFIER EQUAL expr SEMICOLON'''
    variable_name = p[1]
    value = p[3] 

    p[0] = ('assign', variable_name, value)



def p_stmt_assign_to_func_call(p):
    '''assign_to_func_call : IDENTIFIER EQUAL CALL funcCall LPAREN paramList RPAREN SEMICOLON'''  #var = foo(x) 
    var_name = p[1]  # The variable to assign to
    function_name = p[4]  # The function being called
    arguments = p[6]  # The arguments passed to the function
    
    p[0] = ('assign_to_func_call',var_name,  function_name, arguments)                 #EMPECHER LA RECUSRION!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!



def p_stmt_array_create(p):
    '''array_create : IDENTIFIER EQUAL NEW ARRAY LPAREN arithExpr RPAREN SEMICOLON'''
    array_name = p[1]

    p[0] = ('array_create', array_name, p[6])



def p_stmt_array_assign(p):
    '''array_assign : IDENTIFIER LBRACKET arithExpr RBRACKET EQUAL expr SEMICOLON''' #x[9] = i+1


    array_name = p[1]
    index = p[3]

    # Add bounds logic during semantic analysis !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!


    p[0] = ('array_assign', array_name, index, p[6])

    

def p_stmt_if(p):
    '''stmt : IF LPAREN expr RPAREN stmt ELSE stmt'''
    p[0] = ('if', p[3], p[5], p[7])


def p_stmt_while(p):
    '''stmt : WHILE LPAREN expr RPAREN stmt'''

    while_loop_stmt = p[5]


    p[0] = ('while', p[3], while_loop_stmt)

def p_stmt_sequence(p):
    '''stmt : LBRACE stmtList RBRACE'''


    p[0] = ('sequence', p[2])



def p_stmt_return(p):
    '''stmt : RETURN expr SEMICOLON'''
    p[0] = ('return', p[2])


# Expression rules
def p_expr_func_call(p):
    '''funcCall : IDENTIFIER'''
    p[0] = ('func_call', p[1])  


def p_expr_arith(p):
    '''expr : arithExpr'''
    p[0] = p[1]

def p_expr_bool(p):
    '''expr : boolExpr'''
    p[0] = p[1]

def p_expr_array_access(p):
    '''expr : IDENTIFIER LBRACKET arithExpr RBRACKET
            | IDENTIFIER LBRACKET RBRACKET'''  # for the case with empty brackets (array copy)
    if len(p) == 4:
        p[0] = ('array_access', p[1], None)  # No index, just the array
    else:
        p[0] = ('array_access', p[1], p[3])  # Normal array access like x[i]



def p_noprnd_var(p):
    '''noprnd : var'''    
    p[0] = p[1] 

def p_noprnd_num(p):
    '''noprnd : NUMBER'''
    p[0] = ('num', p[1])

def p_boprnd_var(p):
    '''boprnd : var'''  
    p[0] =  p[1]


def p_boprnd_true(p):
    '''boprnd : TRUE'''
    p[0] = True

def p_boprnd_false(p):
    '''boprnd : FALSE'''
    p[0] =  False



def p_var(p):
    '''var : IDENTIFIER'''
    variable_name = p[1]


    p[0] = ('variable', variable_name)  



def p_arithExpr_binOp(p):
    '''arithExpr : arithExpr PLUS arithExpr
                 | arithExpr MINUS arithExpr
                 | arithExpr MULTIPLY arithExpr
                 | arithExpr DIVIDE arithExpr
                 | noprnd'''
    
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = ('arithmetic',p[1], p[2], p[3])
        
            
def p_boolExpr_relOp(p):
    '''boolExpr : arithExpr GT arithExpr
                | arithExpr LT arithExpr
                | arithExpr GTE arithExpr
                | arithExpr LTE arithExpr
                | arithExpr DOUBLEEQUAL arithExpr
                | arithExpr NE arithExpr
                | boolExpr AND boolExpr
                | boolExpr OR boolExpr
                | boprnd'''
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = ('boolean',p[1], p[2], p[3])
def p_error(p):
    if p:
        print(f"Syntax error at '{p.value}' on line {p.lineno}")
    else:
        print("Syntax error at EOF")

def p_empty(p):
    'empty :'
    pass

# Build the parser
def get_parser():
    return yacc.yacc()
