from ldap3 import Server, Connection, ALL

server = Server('127.0.0.1', port=389, get_info=ALL)
conn = Connection(server)
conn.bind()

conn.search(
    search_base='dc=fritz,dc=box',
    search_filter='(cn=*)',
    attributes=['cn', 'telephoneNumber']
)

print(f"Status: {conn.result['description']}")
for entry in conn.entries:
    print(entry)
