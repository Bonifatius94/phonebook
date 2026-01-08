from ldap3 import Server, Connection, ALL

# 1. Connect to your local LDAP server
server = Server('127.0.0.1', port=389, get_info=ALL)
conn = Connection(server)
conn.bind()

# 2. Perform a search
# Ensure the base match matches your perform_search() logic
conn.search(
    # search_base='dc=fritz,dc=box',
    search_base='dc=localhost',
    search_filter='(cn=*)',
    attributes=['cn', 'telephoneNumber']
)

# 3. Print results
print(f"Status: {conn.result['description']}")
for entry in conn.entries:
    print(entry)
