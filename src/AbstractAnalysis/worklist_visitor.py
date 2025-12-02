import copy
from .abstract_env import AbstractEnvAnalyser, AbstractValues
from .warnings import Warnings, WarnType
    
class WorklistVisitor:
    def __init__(self):
        self.arrays_size = {}
        self.abstract_environment = AbstractEnvAnalyser()
        self.conditions = []
        self.warnings = Warnings()

    def visit(self, node):
        """Dispatch to the appropriate visitor method."""
        node_type = node[0]
        method_name = f"visit_{node_type}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        for child in node[1:]:
            self.visit(child)
        
    def visit_program(self, node):
        _, program_body = node 
        main = (program_body[0],program_body[1])
        functions = program_body[2]
        print("Analyzing program...")


        # Step 2: Analyze function bodies
        if functions !=[None]:
            for func in functions:
                self.visit(func)

        # Step 3: Analyze main
        self.visit(main)

    def visit_main(self, node):
        """Visit the main function."""
        _, stmts = node

        print("Analyzing main function...")

        for stmt in stmts:
            self.visit(stmt)

    def visit_function(self, node):
        
        try:
            _,function_name, parameters, body = node #('function', 'incr', ['b'], [('assign', 'b', ('num', 1)), ('return', ('var', 'b', ('num', 1)))])
            for param in parameters:
                self.abstract_environment.env[param[1]] = (AbstractValues.NEG_INFINITE, AbstractValues.POS_INFINITE)
            for node in body:
                self.visit(node)
        except ValueError:
            print(f"Unexpected function node structure: {node}")
            return
        
        print(f"Analyzing function: {function_name}")

        


    def visit_sequence(self, node):
        """Visit a sequence of statements."""
        print(f"Analyzing stmt: {node}")
        _, stmts = node
        for stmt in stmts:
            self.visit(stmt)
        return self.abstract_environment

    def visit_num(self, node):
        _, value = node
        print(f"Analyzing number: {value}")
        return value  
    

    def visit_if(self, node):
        """Visit an if statement."""
        _, condition, then_branch, *else_branch = node  
        match condition:
            case (_, oprnd1, op, oprnd2):
                self.conditions.append((str(oprnd1[1]), op, str(oprnd2[1])))
            case _:
                pass
        old_env = copy.deepcopy(self.abstract_environment)

        self.abstract_environment.apply_conditions(self.conditions)

        then_branch_env = self.visit(then_branch) 

        self.abstract_environment = old_env
        if_condition = self.conditions.pop()
        else_condition = (if_condition[0], self.get_boolean_operator_opposite(if_condition[1]), if_condition[0])
        self.conditions.append(else_condition)

        self.abstract_environment.apply_conditions(self.conditions)

        else_branch_env = self.visit(else_branch[0])

        self.abstract_environment.join(then_branch_env.env, else_branch_env.env)
        self.conditions.pop()
 

    def get_boolean_operator_opposite(self,operator):
        match operator:
            case '<':
                return '>='
            case '<=':
                return '>'
            case '>':
                return '<='
            case '>=':
                return '<'
            case '==':
                return '!='
            case '!=':
                return '=='


    def visit_assign(self, node):
        print("visit_assign")
        _, variable_name, value_node = node 
        print(f"value node is {value_node}")
        if value_node[0] == 'num':
            self.abstract_environment.constant_assign_flow_function(variable_name, value_node[1])
        elif value_node[0] == 'variable':
            self.abstract_environment.variable_assign_flow_function(variable_name, value_node[1])
        elif value_node[0] == 'arithmetic':
            print("arithmetic")
            oprnd1, op, oprnd2 = value_node[1:] 
            print(f"variable {variable_name}")
            WorklistVisitor.handle_arithmetic(self, op, oprnd1, oprnd2, variable_name)
        elif value_node[0] == 'array_access':
            self.visit(value_node)

    def visit_array_create(self, node):
        _, array_name, size = node

        print(f"added array {array_name} with size {size[1]}")

        self.arrays_size[array_name] = size[1]

    def visit_array_access(self, node):
        _, array_name, index = node

        match index:
            case ('variable', var):
                size = self.arrays_size[array_name]
                
                interval = self.abstract_environment.env[var]
                if interval[0] == AbstractValues.NEG_INFINITE or interval[0] < 0:
                    if interval[1] < 0:
                        self.warnings.add_warning(WarnType.ERROR, f"Variable {var} is negative and cannot access array {array_name}")
                    else:
                        self.warnings.add_warning(WarnType.WARNING, f"Variable {var} may be negative and might not be able to access array {array_name}")
                    
                if interval[1] == AbstractValues.POS_INFINITE or interval[0] == AbstractValues.NEG_INFINITE or interval == None:
                    self.warnings.add_warning(WarnType.WARNING, f"Variable {var} is unbounded and may be bigger than array {array_name}'s size.")
                else:
                    if (interval[0] < size) and (interval[1] > size):
                        print("variable may be bigger than array size")
                        self.warnings.add_warning(WarnType.WARNING, f"Variable {var} may be bigger than array {array_name}'s size.")
                    elif interval[0] > size:
                        self.warnings.add_warning(WarnType.ERROR, f"Variable {var} is bigger than array {array_name}'s size.")
            case _:
                pass

    def visit_while(self, node):
        _, boolean_node, sequence_node = node

        match boolean_node:
            case ('boolean', oprnd1, op, oprnd2):
                match (oprnd1, oprnd2):
                    case (('variable', var1), ('variable', var2)):
                        if var1 not in self.abstract_environment.env or var2 not in self.abstract_environment.env:
                            self.handle_while_expression_widening(sequence_node)
                        else:
                            val1 = self.abstract_environment.env[var1]
                            val2 = self.abstract_environment.env[var2]

                            # n is the upper bound of number of iterations of the while loop
                            match op:
                                case '>' | '>=':
                                    n_iterations = val1[1] - val2[1]
                                case '<' | '<=':
                                    n_iterations = val2[1] - val1[1]
                                case '!=':
                                    n_iterations = abs(val2[1] - val1[1])
                                case _:
                                    n_iterations = 0

                                
                            self.handle_while_expression(sequence_node, n_iterations)


            case _:
                pass



    def handle_while_expression_widening(self, node):
        _, statements = node

        for statement in statements:
            match statement:
                case ('assign',variable_name, value):
                    match value:
                        case ('arithmetic', _, op, _):
                            self.abstract_environment.widening(variable_name, op)
                        case _:
                            pass
                case _:
                    pass

    def handle_while_expression(self, node, n_iterations):
        _, statements = node

        if n_iterations == 0:
            return None

        for statement in statements:
            match statement:
                case ('assign', variable_name, value):
                    match value:
                        case ('arithmetic', oprnd1, op, oprnd2):
                            self.handle_arithmetic(op, oprnd1, oprnd2, variable_name, n_apply=n_iterations)
                        case _:
                            pass
                case _:
                    pass




    def handle_arithmetic(self, op, oprnd1, oprnd2, variable_name, n_apply=1):
        print(f"handling arithmetic with operator {op}")
        match op:
            case '+': 
                match (oprnd1, oprnd2):
                    case (('num', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.constant_assign_flow_function(variable_name, val1 + val2)
                    case (('variable', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_sum_flow_function(variable_name, val1, val2)
                    case (('num', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_sum_flow_function(variable_name, val2, val1)
                    case (('variable', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_sum_assign_flow_function(variable_name, val1, val2)
                    
            case '-': 
                match (oprnd1, oprnd2):
                    case (('num', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.constant_assign_flow_function(variable_name, val1 - val2)
                    case (('variable', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_sub_flow_function(variable_name, val1, val2)
                    case (('num', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_sub_flow_function(variable_name, val2, val1)
                    case (('variable', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_sub_assign_flow_function(variable_name, val1, val2)
            case '*': 
                match (oprnd1, oprnd2):
                    case (('num', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.constant_assign_flow_function(variable_name, val1 * val2)
                    case (('variable', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_mult_flow_function(variable_name, val1, val2)
                    case (('num', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_sub_mult_function(variable_name, val2, val1)
                    case (('variable', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_sub_assign_mult_function(variable_name, val1, val2)
            case '/': 
                match (oprnd1, oprnd2):
                    case (('num', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.constant_assign_flow_function(variable_name, val1 / val2)
                    case (('variable', val1), ('num', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_div_flow_function(variable_name, val1, val2)
                    case (('num', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_constant_div_flow_function(variable_name, val2, val1)
                    case (('variable', val1), ('variable', val2)):
                        for i in range(n_apply):
                            self.abstract_environment.variable_div_assign_flow_function(variable_name, val1, val2)

