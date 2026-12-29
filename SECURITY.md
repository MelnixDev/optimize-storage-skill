# Security and privacy

Use only a trusted local folder you control. Keep it stationary during a scan. Do not select a whole drive, a credential directory, a network share or an on-demand cloud folder. Reading files may hydrate placeholders or update access times. Same-device mounts and parent directory swaps are outside the scanner's protection. Never run with elevated privileges.

The CLI reports counts and byte totals. It makes no deletion decisions and stores no index on disk. A matching digest does not prove a file is disposable. The assistant still needs authorization for cleanup. Review its proposed paths and preserve recovery copies.

The scanner stops at the next distinct digest after 100,000 unique values. It skips nested directories deeper than 64 levels and counts those skips as errors. Treat partial results as incomplete. Splitting a scan can miss matches between folders.

Report suspected issues privately to the maintainer using GitHub private vulnerability reporting if available. Include the platform, Python version and a synthetic example. Omit real files, access tokens, personal paths and customer information.
