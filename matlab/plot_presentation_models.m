% ENG 220 Team 15: presentation financial models and J2445 balance.
% Run from MATLAB R2020b or newer. Inputs are the same CSV used in Python.
root = fileparts(fileparts(mfilename('fullpath')));
out = fullfile(root,'figures');
if ~exist(out,'dir'), mkdir(out); end
T = readtable(fullfile(root,'data','model_inputs.csv'),'TextType','string');
get = @(m,p) T.value(T.model==m & T.parameter==p);
teal = [0.09 0.49 0.54]; gold = [0.84 0.60 0.27];
% Slide 15: wage-only cost crossover.
w = get("staffing","annual_wage"); r = get("staffing","hourly_rate");
h = 0:10:1400;
assert(r>0);
figure('Color','w'); plot(h,w+zeros(size(h)),'Color',gold,'LineWidth',2); hold on;
plot(h,r*h,'Color',teal,'LineWidth',2); scatter(w/r,w,40,teal,'filled');
xlabel('Annual shared operator hours'); ylabel('Annual cost (USD)');
title('Illustrative staffing cost crossover (wages only)');
legend('Dedicated wage','Shared service','Crossover','Location','northwest'); grid on;
fprintf('Staffing crossover: %.2f hours/year\n',w/r);
exportgraphics(gcf,fullfile(out,'matlab_staffing_model.png'),'Resolution',180);
% Slide 18: unverified initial local share and hypothetical assistance.
local = get("match","initial_local"); aid = min(local,get("match","state_assistance"));
left = local-aid;
figure('Color','w');
b=barh([aid left; 0 0],'stacked');
b(1).FaceColor=teal; b(2).FaceColor=gold; ylim([0.5 1.5]); yticks(1); yticklabels({'Initial local share'});
xlabel('USD'); title('La Loma initial-increment scenario (unverified)');
legend('Hypothetical aid','Remaining local share','Location','southoutside'); grid on;
fprintf('Illustrative La Loma remaining local share: $%.0f\n',left);
exportgraphics(gcf,fullfile(out,'matlab_match_model.png'),'Resolution',180);
% Slide 19: hypothetical subsidy scenarios on the total waterline estimate.
cost=get("waterline","total_cost");
pct=[0;get("waterline","forgiveness_pct");get("waterline","grant_pct")]/100;
subsidy=cost*pct; debt=cost-subsidy;
figure('Color','w'); b=barh([debt subsidy]/1e6,'stacked');
b(1).FaceColor=gold; b(2).FaceColor=teal;
yticks(1:3); yticklabels({'100% loan','90% forgiveness example','75% grant example'}); set(gca,'YDir','reverse');
xlabel('Millions of USD'); title('Waterline financing scenarios (not offers)');
legend('Repayable principal','Grant / forgiven principal','Location','southoutside'); grid on;
exportgraphics(gcf,fullfile(out,'matlab_waterline_model.png'),'Resolution',180);
% Slide 20: USDA planning grant ceiling.
p=get("planning","max_pct")/100; cap=get("planning","max_grant");
x=0:1000:160000; y=min(p*x,cap);
example=get("planning","eligible_cost");
figure('Color','w'); plot(x,y,'Color',teal,'LineWidth',2); hold on;
scatter(example,min(p*example,cap),40,gold,'filled');
xlabel('Eligible planning cost (USD)'); ylabel('Maximum potential grant (USD)');
title('USDA PPG: potential grant ceiling'); grid on;
fprintf('Planning grant at $%.0f: $%.0f; applicant $%.0f\n',example,min(p*example,cap),example-min(p*example,cap));
exportgraphics(gcf,fullfile(out,'matlab_planning_model.png'),'Resolution',180);
% Slide 10: historical expenditure, not construction progress.
D=readtable(fullfile(root,'data','desalination.csv'),'TextType','string');
J=D(D.record_id=="J2445",:);
assert(J.expended_usd+J.balance_usd==J.amount_usd);
figure('Color','w'); b=barh([J.expended_usd J.balance_usd; 0 0]/1e6,'stacked');
b(1).FaceColor=teal; b(2).FaceColor=gold; ylim([0.5 1.5]); yticks(1); yticklabels({'J2445'});
xlabel('Millions of USD'); title('J2445 appropriation balance, June 2026');
legend('Expended','Remaining','Location','southoutside'); grid on;
exportgraphics(gcf,fullfile(out,'matlab_desalination_balance.png'),'Resolution',180);
