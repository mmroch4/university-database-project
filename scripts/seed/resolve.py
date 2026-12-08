def resolve_matches(direct_matches, to_resolve, allow_batch_assignments=False):
    count = len(to_resolve)
    resolved = [False for _ in range(len(to_resolve))]

    while count != 0:
        i = 0
        progress = False

        while i < len(to_resolve):
            if resolved[i]:
                i += 1
                continue

            a, b = to_resolve[i]

            if allow_batch_assignments and len(b) == 1:
                # all elements in a correspond to the single element in b
                for u in a:
                    for j in b:
                        direct_matches[u] = j

                progress = True
                count -= 1
                resolved[i] = True
                i += 1
                continue

            can_delete = False

            if len(a) == len(b):
                can_delete = True

            a_to_be_removed = []
            b_to_be_removed = []

            for obj in a:
                if obj in direct_matches:
                    a_to_be_removed.append(obj)
                    progress = True

                    if can_delete:
                        b_to_be_removed.append(direct_matches[obj])

            for to_remove in a_to_be_removed:
                a.remove(to_remove)

            for to_remove in b_to_be_removed:
                b.remove(to_remove)

            if len(a) == 0:
                count -= 1
                resolved[i] = True

            if len(a) == 1:
                assert len(b) == 1

                for u in a:
                    for j in b:
                        direct_matches[u] = j

                count -= 1
                resolved[i] = True

            i += 1

        if not progress and count != 0:
            raise RuntimeError(
                "Error: some countries does not have direct correspondence"
            )
