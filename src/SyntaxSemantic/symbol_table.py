


class SymbolTable:
    def __init__(self):
        self.scopes = [{}]  # list of dict, each representing  scope

    
    def add(self, symbol, tk_type=None, Value=None, **kwargs):
        if symbol in self.scopes[-1]:
            raise Exception(f"{symbol} has already been declared in the current scope")
        entry = {"Type": tk_type, "Value": Value}
        entry.update(kwargs)  # Add additional metadata (size for arrays)
        self.scopes[-1][symbol] = entry


        print(f"Added symbol: {symbol} -> {self.scopes[-1][symbol]}")


    def update(self, symbol, Value=None, **kwargs):
        for scope in reversed(self.scopes):
            if symbol in scope:
                scope[symbol].update({"Value": Value})  #multi value for list?
                print(f"Updated symbol: {symbol} -> {scope[symbol]}")
                return
        raise Exception(f"{symbol} has not been declared")
    


    def exists(self, symbol):
        return any(symbol in scope for scope in reversed(self.scopes))

    def get(self, symbol):
        for scope in reversed(self.scopes):
            if symbol in scope:
                return scope[symbol]
        raise Exception(f"{symbol} has not been declared")

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        if len(self.scopes) > 1:
            self.scopes.pop()
        else:
            raise Exception("Cannot exit global scope")
        

    def remove(self, symbol):
        """Remove a symbol from the current scope."""
        current_scope = self.scopes[-1]
        if symbol in current_scope:
            del current_scope[symbol]
        else:
            raise Exception(f"{symbol} is not in the current scope")