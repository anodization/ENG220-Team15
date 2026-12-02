% ENG 220 Team 15 - plot the same source data used by the Python dashboard.
% Run this script from MATLAB. Money is converted from dollars to millions.
root = fileparts(fileparts(mfilename('fullpath')));
out = fullfile(root, 'figures');
if ~exist(out, 'dir'), mkdir(out); end
P = readtable(fullfile(root,'data','nm_comparison.csv'), 'TextType','string');
assert(all(P.funded_to_date_usd + P.not_yet_funded_usd == P.total_cost_usd));
[names,~,idx] = unique(P.community,'stable');
funded = accumarray(idx,P.funded_to_date_usd);
gap = accumarray(idx,P.not_yet_funded_usd);
figure('Color','w','Position',[100 100 900 450]);
b = bar(categorical(names,names),[funded gap]/1e6,'stacked');
b(1).FaceColor = [0.09 0.49 0.54]; b(2).FaceColor = [0.84 0.60 0.27];
ylabel('Millions of dollars'); title('Water and wastewater plans, FY 2026–2030');
legend('Funded to date','Not yet funded','Location','northeast'); grid on;
exportgraphics(gcf,fullfile(out,'matlab_nm_comparison.png'),'Resolution',180);
D = readtable(fullfile(root,'data','deficiencies.csv'),'TextType','string');
[cats,~,idx] = unique(D.category);
counts = accumarray(idx,1);
figure('Color','w','Position',[100 100 900 450]);
barh(categorical(cats,cats),counts,'FaceColor',[0.09 0.49 0.54]);
xlabel('Number of entries'); title('February 2025 notice: deficiency categories'); grid on;
exportgraphics(gcf,fullfile(out,'matlab_deficiencies.png'),'Resolution',180);
C = readtable(fullfile(root,'data','funding_cases.csv'),'TextType','string');
assert(all(C.repayable_usd + C.nonrepayable_usd == C.reported_financing_usd));
figure('Color','w','Position',[100 100 1000 450]);
b = barh(categorical(C.community,C.community),[C.repayable_usd C.nonrepayable_usd]/1e6,'stacked');
b(1).FaceColor=[0.09 0.49 0.54]; b(2).FaceColor=[0.84 0.60 0.27];
xlabel('Millions of dollars'); title('Selected rural water project financing');
legend('Repayable','Grants and forgiven principal','Location','southeast'); grid on;
exportgraphics(gcf,fullfile(out,'matlab_funding_cases.png'),'Resolution',180);
