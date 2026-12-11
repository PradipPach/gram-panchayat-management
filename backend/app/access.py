"""Which role can open which module (same as the screen menu)."""
ROLE_MODULES = {
    "Sarpanch": [1, 5, 7, 11, 12, 13, 14, 15, 17, 19, 20],
    "Upsarpanch": [1, 11, 12, 13, 15, 19],
    "Gram Sevak": list(range(1, 21)),
    "Member": [1, 2, 11, 12, 13, 15],
    "Computer Operator": [2, 3, 4, 5, 6, 7, 8, 10, 16, 18],
    "Water Staff": [8, 11, 17],
    "Sanitation Staff": [11, 13, 17],
    "Citizen": [4, 5, 7, 8, 11, 12, 16, 18],
}
# modules where the role can only look (no add / edit / delete)
READ_ONLY = {
    "Sarpanch": [1, 7, 14, 19, 20],
    "Upsarpanch": [1, 13, 15, 19],
    "Member": [1, 2, 13, 15],
    "Gram Sevak": [1, 19, 20],
}
