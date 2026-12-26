# JSON toolchain checks

Go 1.24 and older lack standard JSON v2. Report the upgrade requirement when
constrained to those versions. In Go 1.25 and 1.26 use GOEXPERIMENT=jsonv2
consistently for build, vet, test, generation and gopls. Setting it does not
change the contract of packages still importing encoding/json.

Go 1.27 includes both v2 packages by default. Recheck experimental code for
removed format and unknown tag options, DiscardUnknownMembers and SkipFunc.
The inline option became embed. Re-evaluate string tags and case folding.
Use go doc against the selected compiler. A single successful local build
cannot validate both experimental and stable tags. See the
[Go 1.27 changes](https://go.dev/doc/go1.27#encodingjsonv2).
