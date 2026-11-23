# Decision Log

1. **Local-first / no paid services:** Build with Python, Parquet, DuckDB and Streamlit on the user's machine.
2. **Development dataset:** Begin with one month to build and test the pipeline; extend to 12 consecutive months after the walking skeleton works.
3. **Airport rule:** Client rule is pickup OR dropoff in `{1, 132, 138}`. Centralized and tested.
4. **Template client mismatch:** Project is customized for Kestrel Gate Transfers; generic MetroCab mention is considered template wording.
5. **CR-1 definition:** Compare revenue including tolls/surcharges/fee components to fare + tip. Explicit component definitions are documented; revise if mentor/client defines revenue differently.
6. **Quarantine:** Invalid records are retained in separate Parquet outputs with reason codes; not silently dropped.
