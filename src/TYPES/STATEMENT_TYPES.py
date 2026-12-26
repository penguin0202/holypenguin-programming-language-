from dataclasses import dataclass
from TYPES.EXPRESSION_TYPES import Expression
from lexer import Token, Position
from TYPES.DATA_TYPES import DATATYPE

@dataclass
class ModuleStatement(): 
    symbol_table: dict[str, DATATYPE]
    code: list["Statement"]
    position: Position

@dataclass
class BlockStatement(): 
    symbol_table: dict[str, DATATYPE]
    code: list["Statement"]
    position: Position

@dataclass
class EOFStatement(): 
    pass

@dataclass
class IntVarDeclStatement(): 
    name: Token
    position: Position

@dataclass
class BoolVarDeclStatement(): 
    name: Token
    position: Position
    
@dataclass
class BreakStatement(): 
    position: Position

@dataclass
class WhileStatement(): 
    condition: Expression
    statement: "Statement"
    position: Position

@dataclass
class IfElseStatement(): 
    condition: Expression
    if_statement: "Statement"
    else_statement: "Statement"
    position: Position

@dataclass
class IfStatement(): 
    condition: Expression
    statement: "Statement"
    position: Position

@dataclass
class ExpressionStatement(): 
    expression: Expression
    position: Position

@dataclass
class PrintStatement(): 
    expression: Expression
    position: Position

@dataclass
class InputStatement():
    name: Token
    position: Position

@dataclass
class FnParameter():
    name: Token
    datatype: DATATYPE

@dataclass
class FnDefStatement(): 
    name: Token
    returns: DATATYPE
    params: list[FnParameter]
    statement: "Statement"
    position: Position

@dataclass
class ReturnStatement(): 
    expression: Expression
    position: Position

@dataclass
class ContinueStatement(): 
    position: Position

Statement = BlockStatement | EOFStatement | IntVarDeclStatement | BoolVarDeclStatement \
    | BreakStatement | WhileStatement | IfElseStatement | IfStatement | ExpressionStatement | ModuleStatement \
    | PrintStatement | InputStatement | FnDefStatement | ReturnStatement | ContinueStatement



"""
@dataclass
class ExternFnStatement(): 
    fn_signature: FnSignature"""