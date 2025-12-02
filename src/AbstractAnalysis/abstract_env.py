from enum import Enum
from sys import maxsize

class AbstractValues(Enum):
    BOTTOM = 0
    TOP = 1
    POS_INFINITE = maxsize
    NEG_INFINITE = - maxsize

class AbstractEnvAnalyser:

    def __init__(self):
        self.env = {}

    
    def constant_assign_flow_function(self, symbol, value):
        """
        used for assignments of constant values in a variable
        x = c (+ d)
        """

        self.env[symbol] = (value, value)
        return (value, value)

    def variable_assign_flow_function(self, symbol, variable):
        """
        used for assignments of a variable inside another variable
        x = y
        """
        if variable not in self.env:
            print(f"Initializing variable '{symbol}' in abstract environment.")
            self.env[symbol] = None  # Default value

        self.env[symbol] = self.env[variable]
        print(f"Updated variable '{symbol}' in abstract environment to value: {variable}")

    def variable_sum_assign_flow_function(self, symbol, var1, var2):
        """
        used for assignment of a sum of variable inside another variable
        x = y + z
        """

        if (var1 not in self.env) or (var2 not in self.env):
            raise Exception("variable not in abstract environment")

        res = (self.env[var1][0] + self.env[var2][0], self.env[var1][1] + self.env[var2][1])
        self.env[symbol] = res
        return res
    
    def variable_sub_assign_flow_function(self, symbol, var1, var2):
        """
        used for assignment of a sum of variable inside another variable
        x = y - z
        """

        if (var1 not in self.env) or (var2 not in self.env):
            raise Exception("variable not in abstract environment")

        res = (self.env[var1][0] - self.env[var2][0], self.env[var1][1] - self.env[var2][1])
        self.env[symbol] = res
        return res
    
    def variable_mult_assign_flow_function(self, symbol, var1, var2):
        """
        used for assignment of a sum of variable inside another variable
        x = y * z
        """

        if (var1 not in self.env) or (var2 not in self.env):
            raise Exception("variable not in abstract environment")

        res = (self.env[var1][0] * self.env[var2][0], self.env[var1][1] * self.env[var2][1])
        self.env[symbol] = res
        return res
    
    def variable_div_assign_flow_function(self, symbol, var1, var2):
        """
        used for assignment of a sum of variable inside another variable
        x = y / z
        """

        if (var1 not in self.env) or (var2 not in self.env):
            raise Exception("variable not in abstract environment")

        res = (self.env[var1][0] / self.env[var2][0], self.env[var1][1] / self.env[var2][1])
        self.env[symbol] = res
        return res


    def variable_constant_sum_flow_function(self, symbol, var, constant):
        """
        used for assignment of a sum of a variable and a numerical value
        x = y + c
        """

        if var not in self.env:
            raise Exception("variable not in abstract environment")

        if (isinstance(self.env[var][0],AbstractValues)):
            res1=self.env[var][0]
        else:
            res1= self.env[var][0] + constant
        if (isinstance(self.env[var][1],AbstractValues)):
            res2=self.env[var][1]
        else:
            res2 =  self.env[var][1] + constant

        
        res = (res1,res2)
        self.env[symbol] = res
        return res
    
    def variable_constant_sub_flow_function(self, symbol, var, constant):
        """
        used for assignment of a sum of a variable and a numerical value
        x = y - c
        """

        if var not in self.env:
            raise Exception("variable not in abstract environment")
        
        
        if (isinstance(self.env[var][0],AbstractValues)):
            res1=self.env[var][0]
        else:
            res1= self.env[var][0] - constant

        if (isinstance(self.env[var][1],AbstractValues)):
            res2=self.env[var][1]
        else:
            res2 =  self.env[var][1] - constant

        
        res = (res1,res2)
        self.env[symbol] = res
        return res

    def variable_constant_mult_flow_function(self, symbol, var, constant):
        """
        used for assignment of a sum of a variable and a numerical value
        x = y * c
        """

        if var not in self.env:
            raise Exception("variable not in abstract environment")
        
        
        if (isinstance(self.env[var][0],AbstractValues)):
            res1=self.env[var][0]
        else:
            res1= self.env[var][0] * constant
        if (isinstance(self.env[var][1],AbstractValues)):
            res2=self.env[var][1]
        else:
            res2 =  self.env[var][1] * constant

        
        res = (res1,res2)
        self.env[symbol] = res
        return res
    
    def variable_constant_div_flow_function(self, symbol, var, constant):
        """
        used for assignment of a sum of a variable and a numerical value
        x = y / c
        """

        if var not in self.env:
            raise Exception("variable not in abstract environment")
        
        
        if (isinstance(self.env[var][0],AbstractValues)):
            res1=self.env[var][0]
        else:
            res1= self.env[var][0] / constant
        if (isinstance(self.env[var][1],AbstractValues)):
            res2=self.env[var][1]
        else:
            res2 =  self.env[var][1] / constant

        
        res = (res1,res2)
        self.env[symbol] = res
        return res
    
    def widening(self, symbol, op):
        match op:
            case "+" | "*":
                self.env[symbol][1] = AbstractValues.POS_INFINITE
            case "-":
                self.env[symbol][0] = AbstractValues.NEG_INFINITE
            case "/":
                self.env[symbol][0] = 0
            case _:
                pass

    def join(self, env1, env2):
        for var in env1:
            if var in env2:
                if env1[var][0] == AbstractValues.NEG_INFINITE or env2[var][0] == AbstractValues.NEG_INFINITE:
                    lower_bound = AbstractValues.NEG_INFINITE
                else:
                    lower_bound = min(env1[var][0], env2[var][0])
                if env1[var][1] == AbstractValues.POS_INFINITE or env2[var][1] == AbstractValues.POS_INFINITE:
                    higher_bound = AbstractValues.POS_INFINITE
                else:
                    higher_bound = max(env1[var][1], env2[var][1])
                self.env[var] = (lower_bound, higher_bound)

    def apply_conditions(self, conditions):
        for condition in conditions:
            match condition:
                case (oprnd1, op, oprnd2):
                    if oprnd1 in self.env and oprnd2 in self.env:
                        self.apply_condition_two_vars
                    elif oprnd1 in self.env and oprnd2 not in self.env:
                        self.apply_condition_one_var_left(oprnd1,op,int(oprnd2))
                    elif oprnd1 not in self.env and oprnd2 in self.env:
                        self.apply_condition_one_var_right(int(oprnd1),op,oprnd2)

    def apply_condition_two_vars(self, var1, op, var2):
        match op:
            case '>':
                if self.env[var1][0] <= self.env[var2][1]:
                    self.env[var1] = (self.env[var2][1] + 1, self.env[var1][1])
            case '>=':
                if self.env[var1][0] < self.env[var2][1]:
                    self.env[var1] = (self.env[var2][1], self.env[var1][1])
            case '<':
                if self.env[var1][1] >= self.env[var2][0]:
                    self.env[var1] = (self.env[var1][0],self.env[var2][0] - 1)
            case '<=':
                if self.env[var1][1] > self.env[var2][0]:
                    self.env[var1][1] = (self.env[var1][0],self.env[var2][0])
            case '==':
                self.env[var1] = self.env[var2]

        self.fix_intervals()

    def apply_condition_one_var_left(self,var,op,const):
        print("peepee" + str(self.env[var]))
        print(self.env)
        print(var)
        match op:
            case '>':
                if self.env[var][0] == AbstractValues.NEG_INFINITE or self.env[var][0] < const:
                    self.env[var] = (const + 1, self.env[var][1])
            case '>=':
                if self.env[var][0] == AbstractValues.NEG_INFINITE or self.env[var][0] < const:
                    self.env[var] = (const, self.env[var][1])
            case '<':
                if self.env[var][1] == AbstractValues.POS_INFINITE or self.env[var][1] > const: 
                    self.env[var] = (self.env[var][0],const - 1)
            case '<=':
                if self.env[var][1] == AbstractValues.POS_INFINITE or self.env[var][1] > const: 
                    self.env[var] = (self.env[var][0],const)
            case '==':
                self.env[var] = (const,const)
        self.fix_intervals()

    def apply_condition_one_var_right(self,const,op,var):
        match op:
            case '>':
                if self.env[var][1] > const or self.env[var][1] == AbstractValues.POS_INFINITE: 
                    self.env[var] = (self.env[var][0],const - 1)
            case '>=':
                if self.env[var][1] > const or self.env[var][1] == AbstractValues.POS_INFINITE: 
                    self.env[var] = (self.env[var][0],const)
            case '<':
                if self.env[var][0] == AbstractValues.NEG_INFINITE or self.env[var][0] < const:
                    self.env[var] = (const + 1, self.env[var][1])
            case '<=':
                if self.env[var][0] == AbstractValues.NEG_INFINITE or self.env[var][0] < const:
                    self.env[var] = (const, self.env[var][1])
            case '==':
                self.env[var] = (const,const)
        self.fix_intervals()

    def fix_intervals(self):
        print(self.env)
        for key, value in self.env.items():
            if value[0] != AbstractValues.NEG_INFINITE and value[1] != AbstractValues.POS_INFINITE:
                if value[0] > value[1]:
                    self.env[key] = (value[1], value[1])
    
                        


            
 