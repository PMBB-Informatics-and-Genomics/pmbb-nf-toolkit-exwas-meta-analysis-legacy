import argparse as ap
import pandas as pd
import sys

def make_arg_parser():
    parser = ap.ArgumentParser(description="Merges multiple SAIGE group files into a single joint group file.")
    parser.add_argument('--input_group_files', nargs='+', required=True, help='List of SAIGE group files to merge.')
    parser.add_argument('--output_file', required=True, help='Path to the output joint group file.')
    return parser

def main():
    args = make_arg_parser().parse_args()

    # Structure: { gene_id: { variant_id: annotation } }
    joint_groups = {}

    for g_file in args.input_group_files:
        print(f"Processing group file: {g_file}")
        
        # Temporary storage to pair 'var' and 'anno' lines within the same file
        pending_vars = {} # gene_id -> list of variants
        
        with open(g_file, 'r') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) < 3:
                    continue # Skip malformed lines
                
                gene_id, line_type, values = parts[0], parts[1], parts[2:]

                if gene_id not in joint_groups:
                    joint_groups[gene_id] = {}

                if line_type == 'var':
                    # If there was a previous 'var' for this gene that didn't get an 'anno'
                    if gene_id in pending_vars:
                        for v in pending_vars[gene_id]:
                            if v not in joint_groups[gene_id]:
                                joint_groups[gene_id][v] = 'other'
                    pending_vars[gene_id] = values
                elif line_type == 'anno':
                    if gene_id in pending_vars:
                        # Map variants to their annotations
                        for v, anno in zip(pending_vars[gene_id], values):
                            joint_groups[gene_id][v] = anno
                        del pending_vars[gene_id]

        # Final check for pending vars at the end of the file
        for gene_id, values in pending_vars.items():
            for v in values:
                if v not in joint_groups[gene_id]:
                    joint_groups[gene_id][v] = 'other'

    print(f"Writing joint group file to: {args.output_file}")
    
    with open(args.output_file, 'w') as out:
        for gene in sorted(joint_groups.keys()):
            variant_map = joint_groups[gene]
            sorted_vars = sorted(variant_map.keys())
            var_list = '\t'.join(sorted_vars)
            out.write(f"{gene}\tvar\t{var_list}\n")

            annos = [variant_map[v] for v in sorted_vars]
            anno_list = '\t'.join(annos)
            out.write(f"{gene}\tanno\t{anno_list}\n")

if __name__ == '__main__':
    main()