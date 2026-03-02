from database import connect

# test-connection with database
if connect():
    print("Connection test passed!")
else:
    print("Connection test failed!")