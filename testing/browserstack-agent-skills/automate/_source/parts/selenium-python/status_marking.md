  - pytest sessions (unittest suites included, run through pytest as in B3) and Robot sessions are
    named and marked by the SDK, failed ones with the assertion. behave sessions are marked too: to
    show why one failed, set its reason to the failing step's message from behave's output with the
    marking call below (keep `failed`). Plain scripts may be left `done`: mark them
    from the runner's result as shown below. (The official sample reports its own status.)
