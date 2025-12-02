class SemanticAnalyzer:
    def __init__(self, symbol_table):
        self.symbol_table = symbol_table
        self.call_stack = []  # Stack to track function calls
    def visit(self, node):
        """Dispatch to the appropriate visitor method."""
        node_type = node[0]
        method_name = f"visit_{node_type}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        """Fallback for unsupported node types."""
        raise Exception(f"No visit_{node[0]} method found for node type: {node[0]}")

    def visit_program(self, node):
        _, program_body = node 
        main = (program_body[0],program_body[1])
        functions = program_body[2]
        print("Analyzing program...")


        # Step 2: Analyze function bodies
        if functions != [None]:
            for func in functions:
                self.visit(func)

        # Step 3: Analyze main
        self.visit(main)

    def visit_main(self, node):
        """Visit the main function."""
        _, stmts = node

        print("Analyzing main function...")

        # Add 'main' to the symbol table
        if not self.symbol_table.exists("main"):
            self.symbol_table.add("main", tk_type="function")

        self.symbol_table.enter_scope()
        for stmt in stmts:
            self.visit(stmt)
        self.symbol_table.exit_scope()

    def visit_function(self, node):
        
        try:
            _,function_name, parameters, body = node #('function', 'incr', ['b'], [('assign', 'b', ('num', 1)), ('return', ('var', 'b', ('num', 1)))])
        except ValueError:
            print(f"Unexpected function node structure: {node}")
            return
        
        if self.symbol_table.exists(function_name):
            raise Exception(f"Function '{function_name}' already declared")

        self.symbol_table.add(function_name, tk_type="function", Value=(parameters, body))
        print(f"Analyzing function: {function_name}")


        """
        #IF YOU WANT TO REMOVE PARAMETERS INITIALIZATION IN THE SYMTABLE YOU SHOULD CUT THIS
        self.symbol_table.enter_scope()

        # at least one parameter (already in the parser)
        if function_name !='main' and not parameters  :
            raise Exception(f"Function '{function_name}' must have at least one parameter.")
    
        # Analyze parameters
        for param in parameters:
            param_name = param[1]  
            if not self.symbol_table.exists(param_name):
                self.symbol_table.add(param_name, tk_type="parameter", Value=0)
                self.worklist_visitor.abstract_environment.parameter_initialize_flow_function(param_name)
            print(f"Analyzing parameter: {param_name}")

        for stmt in body:
            self.visit(stmt)

        self.symbol_table.exit_scope()
        """

    def visit_sequence(self, node):
        """Visit a sequence of statements."""
        print(f"Analyzing stmt: {node}")
        _, stmts = node
        for stmt in stmts:
            self.visit(stmt)

    def visit_assign(self, node):
        """Visit an assignment statement."""
        _, variable_name, value_node = node
        print(f"Analyzing assignment: {variable_name} = {value_node}")

        # array assignments like array[index] = value
        if isinstance(variable_name, tuple) and variable_name[0] == 'array_access':
            _, array_name, index_node = variable_name
            index = self.visit(index_node)

            if not self.symbol_table.exists(array_name):
                raise Exception(f"Array '{array_name}' not declared or initialized.")

            # Retrieve and update the array in the symbol table
            array_info = self.symbol_table.get(array_name)
            array_size = array_info["size"]

            # Validate array type and bounds
            if array_info["Type"] != "array":
                raise Exception(f"'{array_name}' is not an array.")
            if not (0 <= index < array_size):
                raise Exception(f"Index {index} out of bounds for array '{array_name}' with size {array_size}.")

            # Update the array value
            value = self.visit(value_node)
            array_info["Value"][index] = value
            print(f"Updated array '{array_name}' at index {index} to value: {value}.")
            return

        # Regular variable assignment
        value = self.visit(value_node)

        if not self.symbol_table.exists(variable_name):
            if (isinstance(value,list)):
                self.symbol_table.add(variable_name, tk_type="array", Value=value, size=len(value))
            else:
                self.symbol_table.add(variable_name, tk_type="variable", Value=value)
        else:
            self.symbol_table.update(variable_name, Value=value)

        
        

        print(f"Added/Updated variable '{variable_name}' with value: {value}")

    def visit_num(self, node):
        _, value = node
        print(f"Analyzing number: {value}")
        return value  
 
    def visit_variable(self, node):
        """Visit a variable usage."""
        _, variable_name = node # ('var','y',('num',8))

        if not self.symbol_table.exists(variable_name):
            raise Exception(f"Variable '{variable_name}' is not declared.")
        
        


        var_value = self.symbol_table.get(variable_name)["Value"]
        print(f"Analyzing variable: {variable_name} with value: {var_value}")
        return var_value
    
    def visit_if(self, node):
        """Visit an if statement."""
        _, condition, then_branch, *else_branch = node  
        print(f"Analyzing if statement with condition: {node}")

        print(f"Condition is boolean: {condition}")
        
        condition_value = self.visit(condition)  # Evaluate the condition
        if condition_value:  
            self.visit(then_branch)  
        else:
            self.visit(else_branch[0])  
        
    def visit_while(self, node):
        print(f"Analyzing while loop with condition: {node}") #('while', ('boolean', ('variable', 'x'), '>', ('num', 0)), ('sequence', [('assign', 'x', ('arithmetic', ('variable', 'x'), '-', ('num', 2)))]))

        _, condition, body = node

        body = body[1]
        self.symbol_table.enter_scope()
        while self.visit(condition):
            for stmt in body:
                self.visit(stmt)
        self.symbol_table.exit_scope()

    def visit_array_create(self, node):
        _, array_name, size_node = node
        print(f"Creating array '{array_name}'.")

        # Resolve the size of the array
        if isinstance(size_node, tuple) and size_node[0] == 'num':
            size = size_node[1]
        elif isinstance(size_node, tuple) and size_node[0] == 'variable':
            size_var = size_node[1]
            if not self.symbol_table.exists(size_var):
                raise Exception(f"Size variable '{size_var}' not declared.")
            size = self.symbol_table.get(size_var)["Value"]
        else:
            raise Exception("Invalid size type.")

        # Initialize array metadata in the symbol table
        if self.symbol_table.exists(array_name):
            raise Exception(f"Array '{array_name}' is already declared.")
        self.symbol_table.add(array_name, tk_type="array", size=size, Value=[None] * size)
        print(f"Initialized array '{array_name}' with size {size}.")

    def visit_array_assign(self, node):
        _, array_name, index, value = node
        print(f"Analyzing array assignment: {array_name}[{index}] = {value}")


        if not self.symbol_table.exists(array_name):
            raise Exception(f"Array '{array_name}' is not declared.")
        
        array_info = self.symbol_table.get(array_name)

        if array_info["Type"] != "array":
            raise Exception(f"'{array_name}' is not an array.")

        index_value = self.visit(index)

        if not (0 <= index_value < array_info["size"]):
            raise Exception(f"Index out of bounds for array '{array_name}'.")

        
        # Resolve the value to assign
        value_result = self.visit(value)

        # Update the array's Value list
        array_info["Value"][index_value] = value_result
        print(f"Updated array '{array_name}' at index {index_value} to value: {value_result}.")

    def visit_array_access(self, node):
        """
        Handles array access in the form of t[9] or t[index].
        """
        _, array_name, index_node = node
        print(f"Analyzing array access: {array_name}[{index_node}]")

        # Ensure the array is declared and initialized
        if not self.symbol_table.exists(array_name):
            raise Exception(f"Array '{array_name}' not declared or initialized.")

        # Retrieve array metadata
        array_info = self.symbol_table.get(array_name)
        if (array_info["Type"] != "array"):
            raise Exception(f"Array '{array_name}' used as an array but is {array_info["Type"]}.")


        print(f"array INFO  {array_info}")

        array_size = array_info["size"]
        if array_size is None:
            raise Exception(f"Array '{array_name}' does not have a defined size.")
        
         # Handle the case where no index is provided (t[])
        if index_node is None:
            print(f"Accessing entire array '{array_name}'")
            return array_info["Value"]  # Return the entire array

        # Resolve the index value
        index = self.visit(index_node)

        # Check for out-of-bounds access
        if not (0 <= index < array_size):
            raise Exception(f"Index {index} out of bounds for array '{array_name}' with size {array_size}.")

         # Retrieve the value at the index
        value = array_info["Value"][index]
        if value == None:
            raise Exception(f"No value at index {index} of array {array_name} ")
        print(f"Accessed value at {array_name}[{index}] = {value}.")
        return value

    def visit_assign_to_func_call(self, node):
        _, var_name, func_node, arguments = node
        print(f"Analyzing function call: {func_node[1]} with arguments {arguments}")

        func_name = func_node[1]
        if not self.symbol_table.exists(func_name):
            raise Exception(f"Function '{func_name}' is not declared.")



        # Check for recursion
        if func_name in self.call_stack:
            raise Exception(f"Recursion detected: Function '{func_name}' is already in the call stack.")

        # Push the function name onto the call stack
        self.call_stack.append(func_name)

        try:
            func_info = self.symbol_table.get(func_name)
            param_names, func_body = func_info["Value"]

            if len(arguments) != len(param_names):
                raise Exception(f"Function '{func_name}' expects {len(param_names)} arguments, got {len(arguments)}.")

            self.symbol_table.enter_scope()

            for param_name, argument in zip(param_names, arguments):
                if isinstance(argument[1],str): #jsp pk Analyzing function call: incr with arguments [('variable', 7)]
                    argument = self.visit(argument)

                if not self.symbol_table.exists(param_name[1]):
                    self.symbol_table.add(param_name[1], tk_type="parameter", Value=argument)
                else:
                    self.symbol_table.update(param_name[1], tk_type="parameter", Value=argument)

            return_value = None
            for stmt in func_body:
                return_value = self.visit(stmt)

            self.symbol_table.exit_scope()

            if not self.symbol_table.exists(var_name):
                self.symbol_table.add(var_name, tk_type="variable", Value=return_value)
            else:
                self.symbol_table.update(var_name, Value=return_value)

            print(f"Added/Updated variable '{var_name}' with return value: {return_value}")
        finally:
            # Pop the function name off the call stack
            self.call_stack.pop()

    def visit_return(self, node):
        _, return_value = node
        print(f"Returning: {node}")

        return self.visit(return_value)
    
    def visit_arithmetic(self, node):
        """Visit an arithmetic operation."""
        _,left_node, operator,right_node = node
        print(f"Analyzing arithmetic operation: {left_node} {operator} {right_node}")

        left_value = left_node[1]
        right_value = right_node[1]

        if isinstance(left_value, str): 
            left_value = self.symbol_table.get(left_value)['Value']
            
        if  isinstance(right_value, str):
            right_value = self.symbol_table.get(right_value)['Value']

        result = self._evaluate_arithmetic(operator, left_value, right_value)
        print(f"Result of {left_value} {operator} {right_value} = {result}")
        return result

    def _evaluate_arithmetic(self, operator, left_value, right_value):

        """Helper method to evaluate arithmetic operations."""

        
        if isinstance(left_value, tuple): 
            left_value = left_value[1]
            
        if  isinstance(right_value, tuple):
            right_value = right_value[1]

        if operator == '+':
            return left_value + right_value
        elif operator == '-':
            return left_value - right_value
        elif operator == '*':
            return left_value * right_value
        elif operator == '/':
            if right_value == 0:
                raise Exception("Division by zero is not allowed.")
            return left_value // right_value  # Integer division
        else:
            raise Exception(f"Unsupported operator: {operator}")
        
    def visit_boolean(self, node):
        """Visit a boolean operation."""
        _, left_node, operator, right_node = node
        print(f"Analyzing boolean operation: {left_node} {operator} {right_node}")

        left_value = left_node[1]
        right_value = right_node[1]

        if isinstance(left_value, str): 
            left_value = self.symbol_table.get(left_value)['Value']
            
        if  isinstance(right_value, str):
            right_value = self.symbol_table.get(right_value)['Value']


        result = self._evaluate_boolean(operator, left_value, right_value)
        print(f"Result of {left_value} {operator} {right_value} = {result}")
        return result

    def _evaluate_boolean(self, operator, left_value, right_value):
        """Evaluate a boolean operation."""

        if operator == "==":
            return left_value == right_value
        elif operator == "!=":
            return left_value != right_value
        elif operator == ">":
            return left_value > right_value
        elif operator == "<":
            return left_value < right_value
        elif operator == ">=":
            return left_value >= right_value
        elif operator == "<=":
            return left_value <= right_value
        elif operator == "and":
            return left_value and right_value
        elif operator == "or":
            return left_value or right_value
        else:
            raise Exception(f"Unsupported boolean operator: {operator}")

