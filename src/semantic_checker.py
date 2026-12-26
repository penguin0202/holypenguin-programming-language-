from lexer import *
from parser import *
from TYPES.SYMBOL_TYPES import *
from TYPES.DATA_TYPES import DATATYPE
from TYPES.STATEMENT_TYPES import Statement

class LoopContext(): 
    def __init__(self): 
        self.counter = 0
    def enter_one(self): 
        self.counter+=1
    def exit_one(self): 
        assert self.counter > 0, "How the hell can you exit a loop when there isn't one"
        self.counter-=1
    def is_in_one(self) -> bool: 
        return self.counter > 0

class Scope(): 
    def __init__(self, parent_id): 
        self.symbols: dict[str, DATATYPE] = {}
        self.parent_id = parent_id
    def symbol_exists(self, name) -> bool: 
        return name in self.symbols.keys()
    def add_variable(self, name, datatype: DATATYPE, position: Position): 
        if self.symbol_exists(name):
            raise SystemExit(f"Symbol \"{name}\" with this name already exists in your current scope! Its datatype is {self.symbols[name]} and you are trying to add a new symbol with datatype {datatype} at {position}")
        self.symbols[name] = datatype

class SemanticAnalyzer(): 
    def __init__(self): 
        self.next_id: int = 0
        self.current_id: int = -1
        self.scopes: dict[int, Scope] = {}
        self.loops = LoopContext()
    def push_scope(self, parent_id): # parent_id can be -1, to signal the module block, which has no parent
        self.current_id = self.next_id
        self.next_id+=1
        self.scopes[self.current_id] = Scope(parent_id)
        return self.current_id
    def leave_scope(self): # DO NOT POP; current scope will now refer to the parent scope of the current scope
        self.current_id = self.scopes[self.current_id].parent_id   

    # check if expression (not the datatype of it) is assignable
    # variables
    # array accesses (in the future)
    # member accesses (in the future)
    # function calls (if pointers are added, in the future)
    def is_lvalue(self, expression: Expression) -> bool: 
        # next is array access
        # then next is dereferencing (also a function that returns a pointer)
        # if its member access, check every name
        # if its identifier, check if its a function, and then check if its toplevel
        if isinstance(expression, IdentifierExpression):
            return True
        return False

    def lookup_symbol_datatype(self, name, id=None) -> DATATYPE | None: 
        id = self.current_id if id is None else id
        
        if self.scopes[id].symbol_exists(name): 
            return self.scopes[id].symbols[name]
        
        # after a ton of recursion, if no scope at all has the symbol, and you reached the end
        # the end meaning the module scope, which has no parent_id, then say no symbol exists

        if self.scopes[id].parent_id == -1: return None
        
        return self.lookup_symbol_datatype(name, self.scopes[id].parent_id)

    def ensure_datatype(self, given: DATATYPE, expected: DATATYPE, err_loc: str, position: Position) -> None: 
        if given != expected: 
            raise SystemExit(f"Expected {expected.name} value in {err_loc}, but got {given.name} instead: {position}")

    def expression_datatype(self, expression: Expression) -> DATATYPE: # None possibly, because of assignments, i dont know what to return from them
        # also handles assignment; the parser already checked that expressions can have - 
        # at most 1 assignment, and its position is going to be in expr_stmnt s
        match expression: 
            case AssignmentExpression():
                if not self.is_lvalue(expression.lvalue):
                    raise SystemExit(f"lvalue must be lvalue @ {expression.position}")
                lvalue_datatype = self.expression_datatype(expression.lvalue)
                rvalue_datatype = self.expression_datatype(expression.rvalue)
                self.ensure_datatype(rvalue_datatype, lvalue_datatype, "assignment", expression.position)
                return DATATYPE.VOID

            case IntLiteralExpression(): 
                return DATATYPE.INTEGER

            case BoolLiteralExpression(): 
                return DATATYPE.BOOLEAN

            case IdentifierExpression(): 
                variable = self.lookup_symbol_datatype(expression.name)
                if variable is None:
                    raise SystemExit(f"Variable does not exist anywhere in the current scope or any parent scopes: {expression.name} @ {expression.position}")
                return variable
            
            case NegateExpression():
                self.ensure_datatype(self.expression_datatype(expression.operand), DATATYPE.INTEGER, "negation", expression.position)
                return DATATYPE.INTEGER
            
            case NotExpression():
                self.ensure_datatype(self.expression_datatype(expression.operand), DATATYPE.BOOLEAN, "notion", expression.position)
                return DATATYPE.BOOLEAN
            
            case BinaryExprExpression():
                left_datatype = self.expression_datatype(expression.left)
                right_datatype = self.expression_datatype(expression.right)

                match expression.operator:
                    case TokenType.EQUAL_TO | TokenType.NOT_EQUAL_TO: 
                        return DATATYPE.BOOLEAN # don't need to check types?
                    case TokenType.LESS_THAN | TokenType.LESS_THAN_OR_EQUAL_TO | TokenType.GREATER_THAN | TokenType.GREATER_THAN_OR_EQUAL_TO:
                        self.ensure_datatype(left_datatype, DATATYPE.INTEGER, "left operand of comparison operator", expression.position)
                        self.ensure_datatype(right_datatype, DATATYPE.INTEGER, "right operand of comparison operator", expression.position)
                        return DATATYPE.BOOLEAN
                    case TokenType.AND | TokenType.OR:
                        self.ensure_datatype(left_datatype, DATATYPE.BOOLEAN, "left operand of logical operator", expression.position)
                        self.ensure_datatype(right_datatype, DATATYPE.BOOLEAN, "right operand of logical operator", expression.position)
                        return DATATYPE.BOOLEAN
                    case TokenType.ADD | TokenType.SUB | TokenType.MUL | TokenType.DIV | TokenType.MOD:
                        self.ensure_datatype(left_datatype, DATATYPE.INTEGER, "left operand of arithmetic operator", expression.position)
                        self.ensure_datatype(right_datatype, DATATYPE.INTEGER, "right operand of arithmetic operator", expression.position)
                        return DATATYPE.INTEGER
                
                raise SystemExit("literally how")
            
        raise SystemExit("Waht kind of sick expression is this ya bum")

    # will modify statements (aka, the ast) in-place
    def analyze_statements(self, statements: list[Statement], parent_id) -> None: 
        for statement in statements:
            self.analyze_statement(statement, parent_id)

    def analyze_statement(self, statement: Statement, parent_id) -> None: 
        match statement: 

            case IntVarDeclStatement(): 
                self.scopes[self.current_id].add_variable(statement.name.value, DATATYPE.INTEGER, statement.name.position)
            
            case BoolVarDeclStatement(): 
                self.scopes[self.current_id].add_variable(statement.name.value, DATATYPE.BOOLEAN, statement.name.position)

            case BlockStatement() | ModuleStatement():
                scope_id = self.push_scope(parent_id)
                self.analyze_statements(statement.code, scope_id)
                self.leave_scope()

            case IfStatement(): 
                # no need to have a context/stack/a single global (bit) flag for a selection statement
                # because there isnt anything you cant do outside
                # of an if block you can only do inside an if block (e.g. while loops have break and continue
                # ; and functions have return statements)
                condition_datatype = self.expression_datatype(statement.condition)
                self.ensure_datatype(condition_datatype, DATATYPE.BOOLEAN, "if statement condition", statement.condition.position)

                scope_id = self.push_scope(parent_id)
                self.analyze_statement(statement.statement, scope_id)
                self.leave_scope()

            case IfElseStatement():
                # hello, past you here, no need to have a context/stack/a single global (bit) flag
                # because there isnt anything you cant do outside
                # of an if block you can only do inside an if block (e.g. while loops have break and continue
                # ; and functions have return statements)
                condition_datatype = self.expression_datatype(statement.condition)
                self.ensure_datatype(condition_datatype, DATATYPE.BOOLEAN, "if-else statement condition", statement.condition.position)

                scope_id = self.push_scope(parent_id)
                self.analyze_statement(statement.if_statement, scope_id)
                self.leave_scope()

                scope_id = self.push_scope(parent_id)
                self.analyze_statement(statement.else_statement, scope_id)
                self.leave_scope()

            case WhileStatement():
                condition_datatype = self.expression_datatype(statement.condition)
                self.ensure_datatype(condition_datatype, DATATYPE.BOOLEAN, "while statement condition", statement.condition.position)

                scope_id = self.push_scope(parent_id)
                self.loops.enter_one()
                try: # because might error, but STILL have to leave the scope properly, so no future bugs?
                    self.analyze_statement(statement.statement, scope_id)
                finally:
                    self.current_id = scope_id
                    self.loops.exit_one()
                    self.leave_scope()

            case BreakStatement():
                if not self.loops.is_in_one():
                    raise SystemExit(f"Code is not currently in a loop, so break statements are not allowed here: {statement.position}")    

            case ContinueStatement():
                if not self.loops.is_in_one():
                    raise SystemExit(f"Code is not currently in a loop, so continue statements are not allowed here: {statement.position}")

            case FnDefStatement():
                raise SystemExit(
                    f"Function semantic analysis is not implemented for {type(statement).__name__} "
                    f"@ {statement.position}"
                )

            case ReturnStatement(): 
                raise SystemExit(
                    f"Function semantic analysis is not implemented for {type(statement).__name__} "
                    f"@ {statement.position}"
                )

            case ExpressionStatement():
                self.expression_datatype(statement.expression) # i dont need the type, i just need it to check validity

            case PrintStatement(): 
                expression_datatype = self.expression_datatype(statement.expression)
                self.ensure_datatype(expression_datatype, DATATYPE.INTEGER, "print statement expression", statement.expression.position)

            case InputStatement(): 
                variable_datatype = self.lookup_symbol_datatype(statement.name.value)
                if variable_datatype is None:
                    raise SystemExit(f"Variable does not exist: {statement.name.value} @ {statement.name.position}")
                self.ensure_datatype(variable_datatype, DATATYPE.INTEGER, "input statement expression", statement.name.position)












"""case FnDeclStatement(fn_signature, block):
                self.add_function_symbol(fn_signature)

                scope_id = self.push_scope(parent_id)
                functions.enter_function(fn_signature)

                # add parameters into the function (same 'pool' as the local variables)
                for name, datatype in zip(fn_signature.param_names, fn_signature.param_datatypes): 
                    self.add_variable_symbol(name, datatype)

                self.analyze_statements(block.code, scope_id)
                # add parameters into that scope -> make them appear initialized
                # elaborating on my previous comment, after i have all done you know, scope issues, i will move on to - 
                # solving uninitialized issues, where every variable (and function if i allow undefined functions that has a signature) - 
                # will have an additional flag called "initialized". Every initialization will start with this flag being false. -
                # In the case of parameters, the flag will be set to true because it techinically will be *actually initilized* when it's used
                functions.exit_function()
                self.leave_scope()"""

"""            case ReturnStatement(value):
                # no void functions :sad:
                assert functions.is_in_function(), "return EXPRESSION statements can only be used inside functions!" # though i dont know what I am currently in

                # expected type is the type the function, that the return statement here lives in, is supposed to return
                fn: FnSignature = functions.current_function()

                assert self.expression_datatype(value) == fn.returns, f"Cannot return the datatype '{value}' from function '{fn.name}', because it is supposed to return '{fn.returns}'"""

"""case ContinueStatement(): assert loops.is_in_one(), "continue statements can only be used inside loops"""

"""case ExternFnStatement(fn_signature):
                # in contrast to normal functions, DO NOT NEED TO PUSH SCOPE lesgo!!!!
                self.add_function_symbol(fn_signature)
                # congrats, love"""

"""class FunctionContext(): 
    def __init__(self): 
        self.context: list[FnSignature] = [] # it is a stack instead of just a global bit flag because you need the return datatype later on for every single inner function
    def enter_function(self, fn_signature: FnSignature): 
        self.context.append(fn_signature)
    def exit_function(self) -> FnSignature: 
        assert self.is_in_function(), "no function present"
        return self.context.pop(-1)
    def is_in_function(self) -> bool: 
        return len(self.context) > 0
    def current_function(self): 
        assert self.is_in_function(), "no function present"
        return self.context[-1]
functions: FunctionContext = FunctionContext()"""




"""case FnCallExpression(name, args): # {"type": "fn_call", "name": left, "args": parse_function_arguments()}
                # check if function exists
                # then check if parameters are correct-o
                # name = expression["name"]["value"] # im not sure about the ["value"] placement
                # if not symbol_exists(name): error("Function undeclared")
                # fn = assert_function(lookup_symbol(name), "eh... calling a non-function as a function much?")
                # grab datatypes from arguments
                # check if parameters work
                # given_datatypes = []
                # for exp in expression["args"]: 
                #    given_datatypes.append(expression_datatype(exp))
                # given_datatypes = tuple(given_datatypes)
                # now, given_datatypes is a list of strings, each string represents its corresponding -
                # argument's resulting datatype

                # existing_datatypes_S = fn["set"].keys()
                # if given_datatypes not in existing_datatypes_S: error(f"function '{fn} does not have '{given_datatypes}' as a function signature parameters?")

                # i assumey-sume that if block executes to this line, it means that every has gone smoothly ->
                # function exists, and the datatypes of the arguments match one of the 
                # possible list of datatypes inside the set of the function
                # i think i just have ot return the datatype of the function now!!!! yay im so proud of you!!! :)
                # return fn["set"][given_datatypes]["returns"]

                # ignoring named arguments because WHY THE FUCK DID YOU THINK I CAN DO THIS TAIWANGA
                # then, get the datatypes of given parameters
                # use that to get the return inside the set of a function
                pass"""

"""case UnaryAssignmentExpression(operator, variable):
                assert self.is_lvalue(variable), "must be lvalue"
                vt = self.expression_datatype(variable)
                match operator:
                    case "!!": assert vt == "bool"
                    case "++" | "--": assert vt == "int"""

"""case BinaryAssignmentExpression(operator, lvalue, rvalue): # "=" | "+=" | "-=" | "*=" | "/=" | "%=": 
                assert self.is_lvalue(lvalue), "must be lvalue" # from now on, lvalues are already checked for actual lvalue
                lt = self.expression_datatype(lvalue)
                rt = self.expression_datatype(rvalue)
                match operator: 
                    case "=": 
                        # check l-value
                        # (the symbol of the variable (can be member_access) is already gotten using expression_datatype (function returns variable's datatype, is stored in val_datatype))
                        # check ^ datatype -- is it the same as val_datatype (done below)
                        # if expression_datatype(lvalue) != expression_datatype(rvalue): error(f"datatyps not compatable in variable assigning: expected '{lvalue_datatype}', got '{rvalue_datatype}'")
                        # i am not toooo sure about assigning 1 to a float variable, maybe i could promote it
                        # same with char into a string variable
                        assert lt == rt
                    
                    case "+=" | "-=" | "*=" | "/=" | "%=": 
                        # lvalue must be int or float
                        # if lvalue has a datatype of integer, then the rvalues can only result to an integer, because i cannot assign floats to an int
                        # if rvalue is a float though, then rvalue is anything goes, by anything goes i mean numerical thingies

                        assert lt == "int"
                        assert rt == "int"

                        # variable must be float type, because this is true division that results in floats every time, even if it's 6/2
                        # catch phrase is "as accurately as possible, while guranteeing uniformity"""

"""def add_function_symbol(self, fn_signature: FnSignature) -> None: # {'type': 'fn_decl', "returns": datatype, 'name': name, 'args': parameters, "block": parse_block()}
        # check duplicate parameter names
        seen_names: list[str] = []
        for name in fn_signature.param_names: 
            assert name not in seen_names, f"duplicate parameter '{name}'"
            seen_names.append(name)

        if self.scopes[self.current_id].symbol_exists(fn_signature.name): 
            # if name is a symbol that exists, but is not a function, then we can't "overload" a variable
            fn = self.scopes[self.current_id].symbols[fn_signature.name]
            assert isinstance(fn, FnSymbol), "symbol already exists not as a function"

            # generate, from all keys inside the "set" of the function, a list containing all existing param lists
            # no conflicts, good job david *pats head*

            for overload in fn.overloads: 
                assert fn_signature.param_datatypes != overload.datatypes, "duplicate function signature, where datatypes coincide"

            # if code executes here, it means both of the following
            # 1. the new param_datatypes don't coincide with existing ones
            # 2. names dont coincide
            # btw, the checking of the return types is handled by the function context
            fn.add_overload(fn_signature.param_datatypes, fn_signature.param_names, fn_signature.returns)

        else: # if no function set already exists, create new one!
            self.scopes[self.current_id].symbols[fn_signature.name] = FnSymbol(fn_signature.param_datatypes, fn_signature.param_names, fn_signature.returns) # btw, return values can be different across the sets (duh)"""

                    # this is true division, so result will always be a float, even if it's 6 / 2, itll result in 3.0
                    # for integer division, we can make it an operator, or just a function (for "a INT_DIV b", itll result in "toInt(a / b)")
                    # toInt will either round towards 0, or to negative Infinity idkyet, make separate functions
                    # good job thinking of solutions!
                    # to be consistent, division will always result in floats, but inputs can be any num

                    # modulo/remainder must have integer inputs (and integer output ofc too)
                    # modulo or remainder question unanswered

"""# this symbol exists is unlike the Scope's symbol_exists
# this one goes through every parent scope starting from the current scope
# then finds stuff
def symbol_exists(self, name, id=None) -> bool: 
    id = self.current_id if id is None else id
        
    if self.scopes[id].symbol_exists(name): 
        return True
    
    if self.scopes[id].parent_id == -1: # no parent cuz this is module statement
        return False
    
    return self.symbol_exists(name, self.scopes[id].parent_id)"""