from lexer import Token, Position
from TYPES.TOKEN_TYPES import *
from TYPES.STATEMENT_TYPES import *
from TYPES.EXPRESSION_TYPES import *
from dataclasses import dataclass, field
from copy import copy

# there is not variable_initialization function because that would require context

# if you worry about pointers at any point in time during the developmental phase of this project, i will slime you out taiwanigga

PRECEDENCE = {
    TokenType.ASSIGNER: 1,

    TokenType.OR: 2,
    TokenType.AND: 2,

    TokenType.EQUAL_TO: 3,
    TokenType.NOT_EQUAL_TO: 3,

    TokenType.LESS_THAN: 4,
    TokenType.GREATER_THAN: 4,
    TokenType.LESS_THAN_OR_EQUAL_TO: 4,
    TokenType.GREATER_THAN_OR_EQUAL_TO: 4,

    TokenType.ADD: 5,
    TokenType.SUB: 5,
    TokenType.MUL: 6,
    TokenType.DIV: 6,
    TokenType.MOD: 6, 

    #TokenType.L_PAREN: 100, function call is an operator
}

"""    "+=": 1,
    "-=": 1,
    "*=": 1,

    "/=": 1,

    "|=": 1,
    "%=": 1,
    
    #"~=": 1,

    "++": 1,
    "--": 1,

    "!!": 1,
    
    "&?": 2,
    "|": 6,
        #"~": 6, 
    
    """
    


@dataclass
class Parser(): 
    tokens: list[Token] # inputted
    i: int = 0
    e_pos: Position = field(default_factory=Position) # expression start position
    s_pos: Position = field(default_factory=Position) # statement start position



    def EOT(self): return self.i >= len(self.tokens)
    def peek(self) -> Token: return Token(TokenType.EOF, None, Position(-1, -1)) if self.EOT() else self.tokens[self.i]
    def advance(self) -> Token: self.i+=1
    def ensure(self, t: Token, expected_tokentype: TokenType, error_location: str): 
        # error location: expression_statement, if_Statement, expression inside int var declaration, while_Statement, while, etc
        if t.type != expected_tokentype: 
            raise SystemExit(f"Expected {expected_tokentype.name} in {error_location} @ {t.position}; got {t.type.name} instead")
    def consume(self, expected_tokentype: TokenType, error_location: str): 
        if (t := self.peek()).type != expected_tokentype: 
            raise SystemExit(f"Expected {expected_tokentype.name} in {error_location} @ {t.position}; got {t.type.name} instead")
        self.advance()
    
    """def store_expression_position(self, t: Token): 
        self.e_row, self.e_col = t.row, t.col
    def store_statement_position(self, t: Token): 
        self.s_row, self.s_col = t.row, t.col"""

    def parse_atom(self) -> Expression:
        assert not self.EOT(), "Expected value, instead EOF"
        t = self.peek()
        self.e_pos = copy(t.position)
        
        if t.type == TokenType.LITERAL_INT: 
            self.advance()
            return IntLiteralExpression(t.value, self.e_pos)
        
        if t.type == TokenType.LITERAL_BOOL: 
            self.advance()
            return BoolLiteralExpression(t.value, self.e_pos)
        
        if t.type == TokenType.IDENTIFIER: 
            self.advance()
            return IdentifierExpression(t.value, self.e_pos)
        
        if t.type == TokenType.SUB: 
            self.advance()
            inner_atom = self.parse_atom()
            return NegateExpression(inner_atom, self.e_pos)
        
        if t.type == TokenType.NOT: 
            self.advance()
            inner_atom = self.parse_atom()
            return NotExpression(inner_atom, self.e_pos)

        if t.type == TokenType.L_PAREN: 
            self.advance()
            inner_expression = self.parse_expression()
            self.consume(TokenType.R_PAREN, "parenthe-sized expression needs r_paren to end")
            # consume RPAREN
            return inner_expression

        raise SystemExit(f"Unexpected token for parse_atom: {t} @ {self.e_pos}")
    
    def parse_expression(self, min_precedence=0, allow_assignment=False) -> Expression: 
        left = self.parse_atom()
        self.e_pos = copy(left.position)

        while not self.EOT(): 
            t = self.peek() # t must be an operator from now on

            if t.type not in PRECEDENCE.keys(): break # for example, if you get a "}" here, this will eject
            precedence = PRECEDENCE.get(t.type, -1) # im thinking of doing if precedence == -1, eject (same as above), but Ill sleep on it
            if precedence < min_precedence: break # forgot what this does

            if t.type == TokenType.ASSIGNER: 
                if not allow_assignment: raise SystemExit(f"AssignmentInExpression @ {left.position}")
                self.advance()
                right = self.parse_expression(precedence+1)
                left = AssignmentExpression(left, right, t.position)
            elif t.type in [TokenType.ADD, TokenType.SUB, TokenType.MUL, TokenType.DIV, TokenType.MOD
                          , TokenType.OR, TokenType.AND, TokenType.EQUAL_TO, TokenType.NOT_EQUAL_TO
                          , TokenType.LESS_THAN, TokenType.GREATER_THAN, TokenType.LESS_THAN_OR_EQUAL_TO, TokenType.GREATER_THAN_OR_EQUAL_TO]: 
                self.advance()
                right = self.parse_expression(precedence+1)
                left = BinaryExprExpression(t.type, left, right, t.position)

        return left

    def parse_statement(self) -> Statement: 
        if self.EOT(): return EOFStatement()
        t: Token = self.peek()
        self.s_pos = t.position

        if t.type == TokenType.DATATYPE_FN: 
            self.advance()
            t = self.peek()
            if t.type == TokenType.DATATYPE_INT: return_datatype = DATATYPE.INTEGER
            elif t.type == TokenType.DATATYPE_BOOL: return_datatype = DATATYPE.BOOLEAN
            else: raise SystemExit(f"Expected valid datatype, got {t} instead, at position {t.position}")
            self.advance()
            t = self.peek()
            self.ensure(t, TokenType.IDENTIFIER, "Function declaration name")
            function_name = copy(t)
            self.advance()

            # function parameters ...(DATATYPE, NAME, etc.)...
            self.consume(TokenType.L_PAREN, "Function signature parameters")
            params: list[FnParameter] = []
            while not self.EOT(): 
                t = self.peek()
                if t.type == TokenType.R_PAREN: break
                if t.type == TokenType.DATATYPE_INT: datatype = DATATYPE.INTEGER
                elif t.type == TokenType.DATATYPE_BOOL: datatype = DATATYPE.BOOLEAN
                else: raise SystemExit(f"Expected valid datatype for function parameter, got {t} instead, at position {t.position}")
                self.advance()
                t = self.peek()
                self.ensure(t, TokenType.IDENTIFIER, "function parameter name must have name")
                name = copy(t)
                self.advance()
                params.append(FnParameter(name, datatype))
                if self.peek().type == TokenType.R_PAREN: break
                self.consume(TokenType.COMMA, "Function parameter delimeter") # allows trailing commas for no particular reason
            self.consume(TokenType.R_PAREN, "Function parameter endage")

            statement: Statement = self.parse_statement()
            # no function overloading cuz too hard...for now
            return FnDefStatement(function_name, return_datatype, params, statement, self.s_pos)

        if t.type == TokenType.DATATYPE_INT: 
            self.advance()
            t = self.peek()
            self.ensure(t, TokenType.IDENTIFIER, "Integer variable declaration variable name")
            variable_name = copy(t)
            self.advance()
            self.consume(TokenType.SEMICOLON, "end int var decl with semicolon; liek everything else")
            return IntVarDeclStatement(variable_name, self.s_pos)
        
        if t.type == TokenType.DATATYPE_BOOL: 
            self.advance()
            t = self.peek()
            self.ensure(t, TokenType.IDENTIFIER, "boolean variable declaration variable name")
            variable_name = copy(t)
            self.advance()
            self.consume(TokenType.SEMICOLON, "end bool var decl with semicolon; liek everything else")
            return BoolVarDeclStatement(variable_name, self.s_pos)

        if t.type == TokenType.L_BRACKET: 
            self.advance()
            block = BlockStatement({}, [], self.s_pos)
            while not self.EOT(): 
                t = self.peek()
                if t.type == TokenType.R_BRACKET: break
                one_inner_statement = self.parse_statement()
                block.code.append(one_inner_statement)
            # here, either broken out early, or is EOT; I don't know the difference here, that's why I do this check at the end
            self.consume(TokenType.R_BRACKET, "block statement")
            return block
        
        if t.type == TokenType.KEYWORD_IF: 
            self.advance()
            self.consume(TokenType.L_PAREN, "if statement needs starting paren")
            if_condition = self.parse_expression() # make sure checking for expressions ignore the RPAREN if not paired with a LPAREN
            self.consume(TokenType.R_PAREN, "if statement needs ending paren in condition")
            if_statement = self.parse_statement() # peek() will not return the next free token
            if (t := self.peek()).type == TokenType.KEYWORD_ELSE: 
                self.advance()
                else_statement = self.parse_statement()
                return IfElseStatement(if_condition, if_statement, else_statement, self.s_pos)
            return IfStatement(if_condition, if_statement, self.s_pos)

        if t.type == TokenType.KEYWORD_WHILE: 
            self.advance()
            self.consume(TokenType.L_PAREN, "while statement condition")
            while_condition = self.parse_expression()
            self.consume(TokenType.R_PAREN, "while statement condition")
            while_statement = self.parse_statement()
            return WhileStatement(while_condition, while_statement, self.s_pos)

        if t.type == TokenType.KEYWORD_BREAK: 
            self.advance()
            self.consume(TokenType.SEMICOLON, "break statement")
            return BreakStatement(self.s_pos)

        if t.type == TokenType.KEYWORD_PRINT: 
            self.advance()
            print_expression = self.parse_expression()
            self.consume(TokenType.SEMICOLON, "print statement")
            return PrintStatement(print_expression, self.s_pos)

        if t.type == TokenType.KEYWORD_INPUT: 
            self.advance()
            t = self.peek()
            self.ensure(t, TokenType.IDENTIFIER, "input must have variable name")
            variable_name = copy(t)
            self.advance()
            self.consume(TokenType.SEMICOLON, "input statement")
            return InputStatement(variable_name, self.s_pos)
        
        expression_statement = self.parse_expression(allow_assignment=True)
        self.consume(TokenType.SEMICOLON, "expression statement")
        return ExpressionStatement(expression_statement, self.s_pos)
        










"""op_tok: Token = self.peek()
            if op_tok.type != T_TYPES.OPERATOR: break # must be an operator or some sort, not an identifier or whatnot
            operator = op_tok.value
            if operator not in PRECEDENCE.keys(): break
            precedence = PRECEDENCE.get(operator, -1)
            if precedence < min_precedence: break
            self.advance() # consume the operator

            match operator: 
                case "(": 
                    arguments: list[Expression] = [] # no named arguments (at least now yet)
                    # make it so that once a named parameter is, well, named, all consecutive parameter assignation must also be named
                    # look at you using fancy words
                    while not self.EOT(): 
                        if self.match(T_TYPES.DELIMITER, ")"): break
                        arguments.append(self.parse_expression())
                        if self.match(T_TYPES.DELIMITER, ")"): break
                        self.advance(T_TYPES.DELIMITER, ",")
                    self.advance(T_TYPES.DELIMITER, ")")
                    left = FnCallExpression(left, arguments)
                case "++" | "--" | "!!": 
                    assert allow_assignment, "AssignmentInExpression"
                    left = UnaryAssignmentExpression(operator, left)
                    self.advance(T_TYPES.DELIMITER, ";")
                    return left # immediate return cuz there should theoretically be nothing after a "i++;"
                case "=" | "+=" | "-=" | "*=" | "/=" | "%=" | "~=": 
                    assert allow_assignment, "AssignmentInExpression"
                    left = BinaryAssignmentExpression(operator, left, self.parse_expression(precedence+1))
                # operator for appending lists?
                case _: 
                    left = BinaryExprExpression(operator, left, self.parse_expression(precedence+1))"""

"""if t.type == T_TYPES.DATATYPE: 
    self.advance()
    name: Token = self.advance(T_TYPES.IDENTIFIER)
    self.advance(T_TYPES.DELIMITER, ";")
    return VarDeclStatement(name.value, t.value) # no variable declaration an dinitialization in the same place
if t.type == T_TYPES.KEYWORD: 
    self.advance()
    match t.value: 
        case "fn": 
            fn_signature: FnSignature = self.parse_fn_signature()
            self.advance(T_TYPES.DELIMITER, "{")
            return FnDeclStatement(fn_signature, self.parse_block())
        case "extern": # right now this only works with functions, not any variables, plz add functionality
            self.advance(T_TYPES.KEYWORD, "fn")
            return ExternFnStatement(self.parse_fn_signature())
        case "continue": return ContinueStatement()
        case "else": raise SystemExit("what is ts doing here dawg") # not a "top-level" statement starter, only can use in conjunction of if in front
        case "return": 
            exp = self.parse_expression()
            self.advance(T_TYPES.DELIMITER, ";")
            return ReturnStatement(exp)
    raise SystemExit("keyword not keyword, dev error")
else: 
    # allows function calls, and something like x + 5;, variable reassigning, disallows single semicolon, throws unexpected token instead inside the parse_atom func inside parse_expression
    expr: Expression = self.parse_expression(allow_assignment=True)
    self.advance(T_TYPES.DELIMITER, ";")
    return ExpressionStatement(expr)"""

""" for initialization if want to add this
            if (t := self.peek()).type == TokenType.ASSIGNER: 
                    self.advance()
                    if (t := self.peek()).type == TokenType.LITERAL_INT: 
                        integer_value = copy(t)
                        self.advance()"""