% =========================================================================
% SpiroFlow — Simulate and export to CSV
% =========================================================================
% Run after build_spiroflow_simulink.m
% =========================================================================

DEVICE_ID   = 'SPIRO-001';
OUTPUT_FILE = 'spiroflow_output.csv';

% ── Run simulation ────────────────────────────────────────────────────────
fprintf('Running simulation...\n');
out = sim('spiroflow');

% ── Extract results ───────────────────────────────────────────────────────
Q_Ls  = out.Q_Ls;
t_sim = out.t_sim;

% Flatten to column vectors if needed
Q_Ls  = Q_Ls(:);
t_sim = t_sim(:);

fprintf('Raw samples (100 Hz, native model rate) : %d\n', length(Q_Ls));

% =========================================================================
% Block 1 — Trim leading/trailing zero padding
% =========================================================================
% Removes all leading and trailing zero samples in Q_Ls, keeping exactly
% one zero sample before the first non-zero sample and one after the
% last non-zero sample. Acts as a clean start/end marker for the
% platform instead of a long flat run of zeros (model runs to
% StopTime = 6.0 s while exhalation ends at t_end = 5.8 s).
first_nz = find(Q_Ls ~= 0, 1, 'first');
last_nz  = find(Q_Ls ~= 0, 1, 'last');

if isempty(first_nz)
    error('Flow signal is all zero — no valid exhalation detected.');
end

idx_start = max(1, first_nz - 1);
idx_end   = min(length(Q_Ls), last_nz + 1);

Q_Ls  = Q_Ls(idx_start:idx_end);
t_sim = t_sim(idx_start:idx_end);
N     = length(Q_Ls);

fprintf('Trimmed samples           : %d\n', N);
fprintf('Max Q                     : %.4f L/s\n', max(Q_Ls));
fprintf('Min Q                     : %.4f L/s\n', min(Q_Ls));
fprintf('Zeros (expect 2: 1+1)     : %d\n', sum(Q_Ls == 0));

% =========================================================================
% Block 2 — Spirometry parameters (FVC, FEV1, PEF, FEV1/FVC)
% =========================================================================
% Computed on the trimmed signal, with time measured relative to the
% first kept sample (robust regardless of how many leading samples
% Block 1 removed).
t_rel = t_sim - t_sim(1);

FVC          = trapz(t_rel, Q_Ls);
PEF          = max(Q_Ls);
idx1         = t_rel <= 1.0;
FEV1         = trapz(t_rel(idx1), Q_Ls(idx1));
FEV1_FVC_pct = (FEV1 / FVC) * 100;

fprintf('\n── Spirometry results ──────────────────\n');
fprintf('FVC            = %.3f L\n',   FVC);
fprintf('FEV1           = %.3f L\n',   FEV1);
fprintf('PEF            = %.3f L/s\n', PEF);
fprintf('FEV1/FVC       = %.1f%%\n',   FEV1_FVC_pct);
fprintf('────────────────────────────────────────\n');

% =========================================================================
% Block 3 — Simulated end-to-end transmission delay
% =========================================================================
% Random delay between the end of acquisition (last sample) and the
% moment the test finishes uploading to the server. The platform adds
% this value to its own "received at" timestamp to back-compute the
% true end-of-test time, since the CSV itself carries no per-sample
% timestamps.
T_TRANSMIT_MIN = 0.3;     % s — best case (fast WiFi, no retry)
T_TRANSMIT_MAX = 2.5;     % s — worst case (weak signal, retries)
t_transmit = T_TRANSMIT_MIN + (T_TRANSMIT_MAX - T_TRANSMIT_MIN) * rand();

fprintf('Transmission delay        : %.3f s\n', t_transmit);

% =========================================================================
% Block 4 — Write CSV (no timestamps)
% =========================================================================
% Format: DEVICE_ID, Q1, Q2, ..., QN, FVC, FEV1, PEF, FEV1_FVC_pct, t_transmit
%
% No per-sample timestamps: the model samples Q natively at 100 Hz
% (SampleTime/FixedStep = 0.01 s in build_spiroflow_simulink.m), which is
% fixed and known by both the firmware and the platform — so sample
% index alone is enough to reconstruct time (sample i -> i / 100 s).
% This halves the CSV size compared to the previous "t_ms, Q" interleaved
% format.
fid = fopen(OUTPUT_FILE, 'w');
if fid == -1
    error('Cannot open file: %s', OUTPUT_FILE);
end

fprintf(fid, '%s', DEVICE_ID);
for i = 1:N
    fprintf(fid, ',%.6f', Q_Ls(i));
end
fprintf(fid, ',%.6f,%.6f,%.6f,%.2f,%.3f', FVC, FEV1, PEF, FEV1_FVC_pct, t_transmit);
fprintf(fid, '\n');
fclose(fid);

fprintf('\nExported to: %s\n', OUTPUT_FILE);
