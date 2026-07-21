"""
Module for currency exchange
    
This module provides several string parsing functions to implement a simple
currency exchange routine using an online currency service. The primary function
in this module is exchange().
    
Author: Hui Deng
Date: Mar 31, 2026
"""
import introcs
APIKEY = 'YOUR-KEY-HERE-REDACTED-DO-NOT-COMMIT-REAL-KEYS'
default_amt = 1

def before_space(s):
    """
    Returns the substring of s up to, but not including, the first space.

    Example: before_space('Hello World') returns 'Hello'

    Parameter s: the string to slice
    Precondition: s is a string with at least one space in it
    """
    assert type(s)==str, repr(s)+" is not a string"
    assert (" " in s), repr(s) + " does not have a space"
    
    first_space = introcs.find_str(s,' ')
    # print(first_space)
    return s[:first_space]


def after_space(s):
    """
    Returns the substring of s after the first space

    Example: after_space('Hello World') returns 'World'

    Parameter s: the string to slice
    Precondition: s is a string with at least one space in it
    """
    assert type(s)==str, repr(s)+" is not a string"
    assert (" " in s), repr(s) + " does not have a space"

    first_space = introcs.find_str(s,' ')
    return s[first_space+1:]


def first_inside_quotes(s):
    """
    Returns the first substring of s between two (double) quote characters

    Note that the double quotes must be part of the string.  So "Hello World" is a 
    precondition violation, since there are no double quotes inside the string.

    Example: first_inside_quotes('A "B C" D') returns 'B C'
    Example: first_inside_quotes('A "B C" D "E F" G') returns 'B C', because it only 
    picks the first such substring.

    Parameter s: a string to search
    Precondition: s is a string with at least two (double) quote characters inside
    """
    assert type(s)==str, repr(s) + " is not a string"
    assert introcs.count_str(s,'"')>=2, (repr(s) + 
    " does not have a minimum of two (double) quote characters inside")
    # get the position of the first double quote
    open_quote_pos=introcs.find_str(s,"\"")
    # print(open_quote_pos)
    after_first_quote= s[open_quote_pos+1:]
    # print(after_first_quote)
    # get the position of the first closing double quote
    closing_quote_pos=introcs.find_str(after_first_quote,"\"") + open_quote_pos+1
    # print(closing_quote_pos)
    #slice the string in between the two
    result=s[open_quote_pos+1:closing_quote_pos]
    # print(result)
    return result


def get_src(json):
    """
    Returns the src value in the response to a currency query.

    Given a JSON string provided by the web service, this function returns the string
    inside string quotes (") immediately following the substring '"src"'. For example,
    if the json is
        
        '{"success": true, "src": "2 United States Dollars", "dst": "1.772814 Euros", "error": ""}'

    then this function returns '2 United States Dollars' (not '"2 United States Dollars"'). 
    On the other hand if the json is 
        
        '{"success":false,"src":"","dst":"","error":"Source currency code is invalid."}'

    then this function returns the empty string.

    The web server does NOT specify the number of spaces after the colons. The JSON
        
        '{"success":true, "src":"2 United States Dollars", "dst":"1.772814 Euros", "error":""}'
        
    is also valid (in addition to the examples above).

    Parameter json: a json string to parse
    Precondition: a json string provided by the web service (ONLY enforce the type)
    """   
    assert type(json) == str, repr(json) +' is not a string'
    src_pos = introcs.find_str(json,'"src"')
    # print(src_pos)
    after_src = json[src_pos:]
    # print(after_src)

    colon_pos = introcs.find_str(after_src,':')
    after_colon = after_src[colon_pos+1:]
    # print(after_colon)

    result=first_inside_quotes(after_colon)
    return result


def get_dst(json):
    """
    Returns the dst value in the response to a currency query.

    Given a JSON string provided by the web service, this function returns the string
    inside string quotes (") immediately following the substring '"dst"'. For example,
    if the json is
    
        '{"success": true, "src": "2 United States Dollars", "dst": "1.772814 Euros", "error": ""}'

    then this function returns '1.772814 Euros' (not '"1.772814 Euros"'). On the other
    hand if the json is 
    
        '{"success":false,"src":"","dst":"","error":"Source currency code is invalid."}'

    then this function returns the empty string.

    The web server does NOT specify the number of spaces after the colons. The JSON
        
        '{"success":true, "src":"2 United States Dollars", "dst":"1.772814 Euros", "error":""}'
        
    is also valid (in addition to the examples above).

    Parameter json: a json string to parse
    Precondition: a json string provided by the web service (ONLY enforce the type)
    """
    assert type(json) == str, repr(json) +' is not a string'
    dst_pos = introcs.find_str(json,'"dst"')
    # print(dst_pos)
    after_dst = json[dst_pos:]
    # print(after_dst)

    colon_pos = introcs.find_str(after_dst,':')
    after_colon = after_dst[colon_pos+1:]
    # print(after_colon)

    result=first_inside_quotes(after_colon)
    # print(result)
    return result


def has_error(json):
    """
    Returns True if the response to a currency query encountered an error.

    Given a JSON string provided by the web service, this function returns True if the
    query failed and there is an error message. For example, if the json is
        
        '{"success":false,"src":"","dst":"","error":"Source currency code is invalid."}'

    then this function returns True (It does NOT return the error message 
    'Source currency code is invalid'). On the other hand if the json is 
        
        '{"success": true, "src": "2 United States Dollars", "dst": "1.772814 Euros", "error": ""}'

    then this function returns False.

    The web server does NOT specify the number of spaces after the colons. The JSON
        
        '{"success":true, "src":"2 United States Dollars", "dst":"1.772814 Euros", "error":""}'
        
    is also valid (in addition to the examples above).

    Parameter json: a json string to parse
    Precondition: a json string provided by the web service (ONLY enforce the type)
    """ 
    assert type(json) == str, repr(json) +' is not a string'

    err_pos = introcs.find_str(json,'"error"')
    # print(err_pos)
    after_err = json[err_pos:]
    # print(after_err)

    colon_pos = introcs.find_str(after_err,':')
    after_colon = after_err[colon_pos+1:]
    # print(after_colon)

    err_mssg = first_inside_quotes(after_colon)
    # print(err_mssg)

    return bool(err_mssg) and ('false' in json)

    # <('false' in json) and err_mssg> will return the content of the message.
    #because in truth table, for <A and B>:
    #if A is False, the result will be A, <'' and True> -> ''
    #if A is true, the result will be B, <'s' and 123> -> 123
    
def service_response(src,dst,amt):
    """
    Returns a JSON string that is a response to a currency query.

    A currency query converts amt money in currency src to the currency dst. The response 
    should be a string of the form

        '{"success": true, "src": "<src-amount>", "dst": "<dst-amount>", "error": ""}'

    where the values src-amount and dst-amount contain the value and name for the src 
    and dst currencies, respectively. If the query is invalid, both src-amount and 
    dst-amount will be empty, and the error message will not be empty.

    There may or may not be spaces after the colon. To test this function, you should
    choose specific examples from your web browser.

    Parameter src: the currency on hand
    Precondition: src is a nonempty string with only letters

    Parameter dst: the currency to convert to
    Precondition: dst is a nonempty string with only letters

    Parameter amt: amount of currency to convert
    Precondition: amt is a float or int
    """
    assert type(src)==str, repr(src) + ' is not a string'
    # assert len(src) > 0, repr(src) + ' must be non empty'
    assert introcs.isalpha(src), repr(src)+ ' must only be letters'

    assert type(dst)==str, repr(dst) + ' is not a string'
    # assert len(dst) > 0, repr(dst) + ' must be non empty'
    assert introcs.isalpha(dst), repr(dst) + ' must only be letters'

    assert type(amt)==int or type(amt)==float, (repr(amt) + 
    ' is not an integer or float')

    url=('https://ecpyfacforelb.ecornell.com/python/currency/fixed?'
    + 'src='+src+'&dst='+dst+'&amt='+str(amt)+'&key='
    + APIKEY)
    # print(url)

    result = introcs.urlread(url)
    return result


def iscurrency(currency):
    """
    Returns True if currency is a valid (3 letter code for a) currency.

    It returns False otherwise.

    Parameter currency: the currency code to verify
    Precondition: currency is a nonempty string with only letters
    """
    assert type(currency) == str, repr(currency) +' is not a string'
    assert len(currency) > 0, repr(currency) +' should not be empty'
    assert introcs.isalpha(currency)==True,(repr(currency)+
    ' shoud only be letters')
    
    url = service_response(currency,currency, default_amt)
    # print(url)
    return not has_error(url)


def exchange(src,dst,amt):
    """
    Returns the amount of currency received in the given exchange.

    In this exchange, the user is changing amt money in currency src to the currency 
    dst. The value returned represents the amount in currency currency_to.

    The value returned has type float.

    Parameter src: the currency on hand
    Precondition: src is a string for a valid currency code

    Parameter dst: the currency to convert to
    Precondition: dst is a string for a valid currency code

    Parameter amt: amount of currency to convert
    Precondition: amt is a float or int
    """
    assert type(src) == str, repr(src) +' is not a string'
    assert iscurrency(src)== True, repr(src) +' is not a a valid currency'
    assert type(dst) == str, repr(dst) +' is not a string'
    assert iscurrency(dst)== True, repr(dst) +' is not a a valid currency'
    assert type(amt) == float or type(amt) == int, (repr(amt) +
    ' is not a float or integer')

    url = service_response(src, dst, amt)
    # print(url)
    converted = get_dst(url)
    # print(converted)
    result = before_space(converted)
    # print(result)
    return float(result)


    