#!/usr/bin/env bash
set -euo pipefail

METRICS_DIR=/workspace/mcE-and-mDERS
MCE="$METRICS_DIR/mCE.py"
OUT="$METRICS_DIR/recomputed_mce"

mkdir -p "$OUT/scared" "$OUT/hamlyn" "$OUT/c3vd"

echo "============================================================"
echo "SCARED"
echo "============================================================"

S_BASE=/workspace/Monodepth2/corruptions_summary.csv
S_AF=/workspace/repos/AF-SfMLearner/corruptions_summary.csv
S_ENDODAC=/workspace/ENDO-DAC/corruptions_summary.csv
S_ENDOSFM=/workspace/repos/Endo-SfM-Learner-new-try/corruptions_summary_endosfm.csv
S_MONOVIT=/workspace/monodepth2_monovit/corruptions_summary.csv
S_MONOIIT=/workspace/endo-manydepth/endo-manydepth-master/manydepth/corruptions_summary.csv

python "$MCE" "$S_BASE" "$S_BASE" --output_csv "$OUT/scared/monodepth2.csv"
python "$MCE" "$S_BASE" "$S_AF" --output_csv "$OUT/scared/af_sfmlearner.csv"
python "$MCE" "$S_BASE" "$S_ENDODAC" --output_csv "$OUT/scared/endodac.csv"
python "$MCE" "$S_BASE" "$S_ENDOSFM" --output_csv "$OUT/scared/endo_sfmlearner.csv"
python "$MCE" "$S_BASE" "$S_MONOVIT" --output_csv "$OUT/scared/monovit.csv"
python "$MCE" "$S_BASE" "$S_MONOIIT" --output_csv "$OUT/scared/monoiit.csv"

echo
echo "============================================================"
echo "HAMLYN"
echo "============================================================"

H_BASE=/workspace/Monodepth2/results_hamlyn_monodepth/hamlyn_monodepth_weights19/severity_summary_monodepth_hamlyn.csv
H_AF=/workspace/repos/AF-SfMLearner/results_hamlyn_asfm/hamlyn_afsm_weights19/severity_summary_asfm_hamlyn.csv
H_ENDODAC=/workspace/ENDO-DAC/results_hamlyn_endodac/hamlyn_endodac_weights19/severity_summary_endodac_hamlyn.csv
H_ENDOSFM=/workspace/repos/Endo-SfM-Learner-new-try/hamlyn_corruptions_summary_endosfm_test24.csv
H_MONOVIT=/workspace/monodepth2_monovit/results_hamlyn_monovit/hamlyn_monovit_weights19/severity_summary_monovit_hamlyn.csv
H_MONOIIT=/workspace/endo-manydepth/endo-manydepth-master/manydepth/results_hamlyn_monoIIT/hamlyn_monoIIT_weights19/severity_summary_monoIIT_hamlyn.csv

python "$MCE" "$H_BASE" "$H_BASE" --output_csv "$OUT/hamlyn/monodepth2.csv"
python "$MCE" "$H_BASE" "$H_AF" --output_csv "$OUT/hamlyn/af_sfmlearner.csv"
python "$MCE" "$H_BASE" "$H_ENDODAC" --output_csv "$OUT/hamlyn/endodac.csv"
python "$MCE" "$H_BASE" "$H_ENDOSFM" --output_csv "$OUT/hamlyn/endo_sfmlearner.csv"
python "$MCE" "$H_BASE" "$H_MONOVIT" --output_csv "$OUT/hamlyn/monovit.csv"
python "$MCE" "$H_BASE" "$H_MONOIIT" --output_csv "$OUT/hamlyn/monoiit.csv"

echo
echo "============================================================"
echo "C3VD"
echo "============================================================"

C_BASE=/workspace/Monodepth2/eval_outputs/c3vd_md2_omni_undist_mask_corruptions_w19/c3vd_corruptions_by_severity.csv
C_AF=/workspace/repos/AF-SfMLearner/logs/corruptions_eval/c3vd_corruptions_w19/summary_by_severity.csv
C_ENDODAC=/workspace/ENDO-DAC/results_c3vd_corruptions/c3vd_endodac_corruptions/summary_by_severity.csv
C_ENDOSFM=/workspace/repos/Endo-SfM-Learner-new-try/c3vd_corruptions_summary_endosfm.csv
C_MONOVIT=/workspace/monodepth2_monovit/eval_outputs/c3vd_monovit_omni_undist_mask_w19_corruptions/c3vd_corruptions_by_severity.csv
C_MONOIIT=/workspace/endo-manydepth/endo-manydepth-master/manydepth/c3vd_monoiit_corruptions_summary_2026-04-26.csv

python "$MCE" "$C_BASE" "$C_BASE" --output_csv "$OUT/c3vd/monodepth2.csv"
python "$MCE" "$C_BASE" "$C_AF" --output_csv "$OUT/c3vd/af_sfmlearner.csv"
python "$MCE" "$C_BASE" "$C_ENDODAC" --output_csv "$OUT/c3vd/endodac.csv"
python "$MCE" "$C_BASE" "$C_ENDOSFM" --output_csv "$OUT/c3vd/endo_sfmlearner.csv"
python "$MCE" "$C_BASE" "$C_MONOVIT" --output_csv "$OUT/c3vd/monovit.csv"
python "$MCE" "$C_BASE" "$C_MONOIIT" --output_csv "$OUT/c3vd/monoiit.csv"

echo
echo "Finished. Recomputed mCE CSVs are in:"
echo "$OUT"