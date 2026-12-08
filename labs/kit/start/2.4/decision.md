# Decisions on the producer's two changes

## change-a

(Each change on the branch, its kind and class, and the version step it needs. What you
changed on the branch so the workflow accepts it.)

## change-b

(Why the workflow rejects it, which consumer reads each changed field and what breaks for
them, and how the producer can make the same change without breaking anyone: expand,
migrate, then contract, with the versions each step takes.)

## compat_rules.yml

(Which change kinds you made breaking, and why each one breaks a consumer.)
