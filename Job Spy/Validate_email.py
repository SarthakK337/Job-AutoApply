from verify_email import verify_email

# Single email verification
# result = verify_email('g.dudkiewicz@start.io')
# print(result)  # True/False

# Bulk verification
# emails = ['gil@start.io',	'gdudkiewicz@start.io',	'g.dudkiewicz@start.io','shira.hoffer@start.io','shira@start.io','shoffer@start.io', 's.hoffer@start.io', 'yaniv.avraham@start.io',	'yaniv@start.io','yavraham@start.io',	'y.avraham@start.io']
# results = verify_email(emails)
# print(results)  # [True, False]

# Debug mode for detailed information
verify_email('sarthak.khokhar@start.io', debug=True)
