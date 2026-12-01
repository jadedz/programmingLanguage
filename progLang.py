from cmput274 import *


def strToTokenList(s):
  '''
  strToTokenList takes a string that represents a valid fimpl program
                 and returns the sequential LList of tokens that
                 appear in that program.
  
  s       - str
  returns - LList of str

  Examples:
    strToTokenList("mul add -3 5 sub 1 -4 ") 
        -> LL("mul", "add", "-3", "5", "sub", "1", "-4")
    strToTokenList("add      -2\n\n   \t4") 
        -> LL("add", "-2", "4")
  '''
  concat = lambda l1, l2: foldr(l1, cons, l2)

  def sTTHelper(start, i, asf):
    '''
    STTHelper goes through each character in s, starting at index i,
      determines if theres a space, and returns a LList of each valid
      word [start:i] in s with no spaces

    start - int
    i - int
    asf - LList of str
    returns - LList of str

    Examples:
      s = 'try me \tbud'
      sTTHelper(0,0,LL()) -> LL('try', 'me', 'bud')
      sTTHelper(4,5,LL('try')) -> LL('try', 'me', 'bud')
    '''
    if i >= len(s):
      if start < i:
        return concat(asf, LL(s[start:i])) #captures last case if no space at end
      return asf
    if s[i] == ' ' or s[i] == '\n' or s[i]== '\t': #splits when space
      if start < i:
        return sTTHelper(i+1, i+1, concat(asf,LL(s[start:i]))) #new start jumps past space, < indicates [start != i != space] there4 previous word just ended and captured
      return sTTHelper(i+1, i+1, asf) # if start == i, previous char was a space and not captured
    return sTTHelper(start, i+1, asf) #normal word: move i forward, keep start
  
  return sTTHelper(0,0, empty())


def isIdentifier(s):
  '''
  isIdentifier returns True if the given string is a valid fimpl
               identifier, False otherwise.

  s       - str
  returns - bool

  Examples:
    isIdentifier("foo") -> True
    isIdentifier("Foo") -> False
    isIdentifier("add") -> False
    isIdentifier("xDIM") -> True
  '''
  keywords = LL('add', 'sub', 'mul', 'div')
  if s == '':
    return False
  if not (s[0] >= 'a' and s[0] <= 'z'):
    return False
  for char in s:
    if not ((char >= 'a' and char <= 'z') or (char >= 'A' and char <= 'Z')):
      return False
  return foldr(keywords, lambda x,prev: x != s and prev, True) #true if s isnt found in keyword llist


'''
An ExprTree is one of:
 - LL("ident", str)
 - LL("intLit", int)
 - LL("binOp", Operator, ExprTree, ExprTree)

An Operator is one of:
 - "add"
 - "mul"
 - "div"
 - "sub"
'''

def isIntStr(n):
  '''
  isIntStr returns true if n is an interger

  n - str
  returns - bool

  Examples:
  isIntStr('-9') -> True
  isIntStr('55555') -> True
  isIntStr('') -> False
  '''
  if n == '':
    return False
  if n[0] == '-':
    n = n[1:]
  if n == '':
    return False
  for char in n:
    if not (char >= '0' and char <= '9'):
      return False
  return True

def isOperator(o):
  '''
  returns true if given string is an operator

  o - str
  returns - bool

  Examples:
  isOperator('add') -> True
  isOperator('lol') -> False
  '''
  operator = LL('add', 'sub', 'mul', 'div')
  return foldr(operator, lambda x,prev: x == o or prev, False)

def tokensToExprTree(tokens):
  '''
  tokensToExprTree parses the first complete expression in the LList of tokens
                   into an ExprTree and returns a pair of the form
                   LL(ExprTree, LList) where the first item is the ExprTree
                   that represents the given expression, and the second item
                   is the parameter tokens but without any of the tokens that
                   were used to construct this expression

  tokens  - A LList of str
  returns - A LL(ExprTree, LList of Str)

  Examples:
    tokensToExprTree(LL("add", "-2", "4"))
      -> (('binOp',
           'add',
           ('intLit', -2),
           ('intLit', 4)),
         ())
    tokensToExprTree(LL("x", "5", "add", "3", "y"))
      -> (("ident", "x"),
          ("5", "add", "3", "y"))
    tokensToExprTree(LL("add", "x", "add", "5", "3", "mul", "10", "2"))
      -> (('binOp', 
           'add',
            ('ident', 'x'),
            ('binOp', 'add',
              ('intLit', 5),
              ('intLit', 3)
            )
          )
          ("mul", "10", "2")
         )
  '''
  if isEmpty(tokens):
    return empty()

  if isIdentifier(first(tokens)):
    return LL(LL('ident', first(tokens)), rest(tokens))
  
  if isIntStr(first(tokens)):
    return LL(LL('intLit', int(first(tokens))), rest(tokens))
  
  if isOperator(first(tokens)):
    leftPair = tokensToExprTree(rest(tokens))
    afterLeft = first(rest(leftPair))
    return LL(LL('binOp', first(tokens), 
                 first(leftPair), #left tree / operand
                       first(tokensToExprTree(afterLeft))), #right tree / operand
                       first(rest(tokensToExprTree(afterLeft))))#unused tokens


def lookup(key, pairs):
  '''
  lookup returns the value associated with the given key in the
         LList of pairs. May assume the key exists in the LList
         of pairs

  key     - X
  pairs   - LList of LL(X, Y)
  returns - Y

  Examples:
    lookup("x", LL(LL("x", 5), LL("y", 10))) -> 5
    lookup("y", LL(LL("x", 5), LL("y", 10))) -> 10
    lookup(0, LL(LL(0, -100), LL(1, 23))) -> -100
  '''

  while not isEmpty(pairs):
    if key == first(first(pairs)):
      return first(rest(first(pairs)))
    pairs = rest(pairs)
  return None

def evalExpr(eTree, defns, mem):
  '''
  evalExpr returns the result of evaluating the given ExprTree eTree given
           the provided identifier definitions in the LList of pairs defns

  eTree   - an ExprTree
  defns   - a LList of LL(str, int)
  mem     - a LList of LL(int, int)
  returns - int

  Examples:
    evalExpr(first(tokensToExprTree(strToTokenList("mul add -3 5 sub 1 -4 "))),
            LL(), LL()) -> 10

    evalExpr(first(tokensToExprTree(strToTokenList("add x 3"))),
            LL(LL("x", 0)), LL(LL(0, 2))) -> 5

    evalExpr(first(tokensToExprTree(strToTokenList("add x 3"))),
            LL(LL("x", 5)), LL(LL(5, -25))) -> -22
  '''
  if first(eTree) == 'intLit':
    return first(rest(eTree))

  if first(eTree) == 'ident':
    location = lookup(first(rest(eTree)), defns)
    return lookup(location, mem)

  if first(eTree) == 'binOp':
    operator = first(rest(eTree))
    left = evalExpr(first(rest(rest(eTree))), defns, mem)
    right = evalExpr(first(rest(rest(rest(eTree)))), defns, mem)
    if operator == 'add':
      return left + right
    if operator == 'sub':
      return left - right
    if operator == 'mul':
      return left * right
    return left//right
  

def main():
  testExact("tList1", LL("mul", "add", "-3", "5", "sub", "1", "-4"),
            strToTokenList, "mul add -3 5 sub 1 -4 ")
  testExact("tList2", LL("add", "-2", "4"),
            strToTokenList, "add      -2\n\n   \t4")
  testExact("tList3", LL('try', 'me', 'bud'), strToTokenList, 'try me bud')

  testExact("isID1", True, isIdentifier, "foo")
  testExact("isID2", False, isIdentifier, "Foo")
  testExact("isID3", False, isIdentifier, "add")
  testExact("isID4", True, isIdentifier, "xDIM")
  testExact("isID5", False, isIdentifier, "div5")
  testExact("isID6", True, isIdentifier, "hElLo")
  
  testExact("exprTree1", 
            LL(LL('binOp',
                  'add',
                  LL('intLit', -2),
                  LL('intLit', 4)),
              LL()), 
            tokensToExprTree, 
            LL("add", "-2", "4"))

  testExact("exprTree2",
            LL(LL('binOp',
                  'add',
                  LL('ident', 'x'),
                  LL('binOp', 'add',
                     LL('intLit', 5),
                     LL('intLit', 3))),
                LL("mul", "10", "2")),
            tokensToExprTree,
            LL("add", "x", "add", "5", "3", "mul", "10", "2"))

  testExact("exprTree3",
            LL(LL('binOp', 'add', LL('ident', 'four'), LL('ident', 'five')), LL()),
            tokensToExprTree, LL('add', 'four', 'five'))


  testExact("lookup1", 5, lookup, "x", LL(LL("a", 3), LL("x", 5)))
  testExact('lookup2', 2, lookup, 5, LL(LL(1,5),LL(5,2)))
  testExact('lokup3', None, lookup, 'x', LL(LL('z',2,),LL(2,1)))

  
  fimplProg1 = "mul add -3 5 sub 1 -4 "
  genTree = lambda prog: first(tokensToExprTree(strToTokenList(prog)))
  testExact("eval1", 10, evalExpr,
            genTree(fimplProg1), empty(), empty())
  fimplProg2 = "add x 3"
  defns1 = LL(LL("x", 0))
  mem1 = LL(LL(0, 2))
  testExact("eval2", 5, evalExpr, 
            genTree(fimplProg2), defns1, mem1)

  defns2 = LL(LL("x", 0))
  mem2 = LL(LL(0, -25))
  testExact("eval2", -22, evalExpr, 
            genTree(fimplProg2), defns2, mem2)

  testExact('eval3', 321, evalExpr, first(tokensToExprTree(strToTokenList('lol x 3'))), LL(LL('lol', 5), LL('x', 6)), LL(LL(5, 321), LL(6, 123)))

  runTests()

if __name__ == "__main__":
  main()
