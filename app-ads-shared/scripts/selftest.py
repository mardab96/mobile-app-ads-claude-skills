#!/usr/bin/env python3
"""Self-test for the app-ads-shared helpers.

Runs every helper on the sample CSVs and on edge cases, and checks the output.
Needs only the Python 3 standard library. Writes temporary files only in the
system temp folder.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "examples", "data")
TEMPLATES = os.path.join(HERE, "..", "templates")

FAILURES = []


def run(script, *args):
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, script), *args],
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout, result.stderr


def sample(name):
    return os.path.join(DATA, name)


def temp_csv(text):
    handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    handle.write(text)
    handle.close()
    return handle.name


def check(name, condition, detail=""):
    if condition:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name} {detail}")
        FAILURES.append(name)


def has_all(out, lines):
    return all(line in out for line in lines)


def example_block(skill):
    path = os.path.join(HERE, "..", "..", skill, "SKILL.md")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    section = text.split("## Practical example", 1)[1]
    start = section.index("```text") + len("```text")
    return section[start:section.index("```", start)].splitlines()


def sample_checks():
    cpu = sample("cpu_campaigns.csv")
    code, out, _ = run("cpu.py", cpu, "--window-days", "30")
    check(
        "cpu sample",
        code == 0
        and has_all(
            out,
            [
                "google_app_android_prospecting\t9600.00\t6400\t128\t1.50\t75.00\t2.0%\tok",
                "meta_app_ios_prospecting\t7000.00\t3000\t40\t2.33\t175.00\t1.3%\tok",
                "meta_app_ios_retargeting\t1800.00\t450\t14\t4.00\t128.57\t3.1%\tinsufficient_volume",
                "unattributed\t0.00\t900\t40\tn/a\tn/a\t4.4%\tunattributed",
                "account\t30000.00\t17150\t338\t1.75\t88.76\t2.0%\tok",
                "android\t14000.00\t10400\t172\t1.35\t81.40\t46.7%\t57.7%\tfull\tlower_cost",
                "ios\t16000.00\t5850\t126\t2.74\t126.98\t53.3%\t42.3%\tmodelled\thigher_cost",
                "= 1.56 (T25)",
                "T17:\t",
                "T18:\t",
            ],
        ),
        out,
    )
    code, out, _ = run(
        "cpu.py", cpu, "--window-days", "30", "--compare", sample("cpu_previous.csv"), "--affordable-cost", "80.39",
        "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30",
    )
    check(
        "cpu compare",
        code == 0
        and has_all(
            out,
            [
                "google_app_android_prospecting\t+44.0%\t+32\t91.66\tover_affordable",
                "google_app_ios_prospecting\t+20.0%\t+6\tn/a\twithin_noise",
                "meta_app_ios_prospecting\t+27.3%\t+2\tn/a\twithin_noise",
                "meta_app_ios_retargeting\t+5.9%\t+1\tn/a\tneeds_data",
                "account\t+25.7%\t+45\t136.29\tweak_gain",
                "os_excluded:\t40 paying users in unattributed rows are not in this table (T17). By os: ios 40.",
                "t17_os:\tandroid 0 of 172 paying users (0.0%); ios 40 of 166 paying users (24.1%, at or above T17).",
                "maturity:\tok.",
                "compare_rule:\t",
            ],
        ),
        out,
    )

    code, out, _ = run("conversion_rate.py", sample("conversion_cohorts.csv"), "--as-of", "2026-11-16", "--trial-days", "7")
    check(
        "conversion_rate sample",
        code == 0
        and has_all(
            out,
            [
                "google_app_android_prospecting\t6300\t5600\t700\t153\t2.73%\tok",
                "meta_app_ios_prospecting\t8100\t7200\t900\t72\t1.00%\tweak_install_to_paid",
                "meta_app_ios_lookalike\t360\t270\t90\t10\t3.70%\tinsufficient_volume",
                "unattributed\t540\t480\t60\t22\t4.58%\tunattributed",
                "account\t24300\t21550\t2750\t481\t2.23%\t-",
                "maturity_rule:\t",
            ],
        ),
        out,
    )
    code, out, _ = run("retention.py", sample("retention_cohorts.csv"), "--as-of", "2026-11-16")
    check(
        "retention sample",
        code == 0
        and has_all(
            out,
            [
                "google_app_ios_prospecting\t3600\t3200\t400\t709\t22.2%\tok",
                "meta_app_ios_prospecting\t8100\t7200\t900\t647\t9.0%\tweak_d7_retention",
                "account\t23760\t21070\t2690\t2811\t13.3%\t-",
                "maturity_rule:\t",
            ],
        ),
        out,
    )
    code, out, _ = run("roas_horizon.py", sample("roas_cohorts.csv"), "--as-of", "2026-11-16", "--net-share", "0.85")
    check(
        "roas_horizon sample",
        code == 0
        and has_all(
            out,
            [
                "google_app_android_prospecting\t2026-05-15\t12000.00\t160\t0.21\t0.53\t0.92\t1.17\td180\tslow_payback",
                "google_app_ios_prospecting\t2026-05-15\t10000.00\t120\t0.32\t0.77\t1.15\t1.45\td90\tpaid_back",
                "meta_app_ios_prospecting\t2026-05-15\t9000.00\t60\tskan_only\tskan_only\tskan_only\tskan_only\tn/a\tskan_only\tn/a\tskan_only",
                "meta_app_android_prospecting\t2026-05-15\t9000.00\t60\t0.11\t0.30\t0.49\t0.62\tnot_yet\tnot_paid_back",
                "meta_app_android_prospecting\t2026-07-31\t6000.00\t70\t0.21\t0.57\t0.88\timmature\tnot_yet\tbehind",
                "google_app_android_prospecting\t2026-10-25\t5000.00\t40\t0.15\timmature\timmature\timmature\tnot_yet\topen",
                "payback_rule:\t",
            ],
        ),
        out,
    )
    check("roas_horizon sample early read and affordable cost", code == 0 and "affordable:\t" in out and "117.84" in out and "payers counted by day 30" in out and "early_read:\t" in out and "behind_pace" in out and "ratio 4.33 from 3 matured cohorts" in out, out)
    check("roas_horizon sample per-campaign ceilings use payers counted by day 30", "d180\tslow_payback\t110.50\tfull" in out and "not_yet\tbehind\t131.75\tfull" in out, out)
    code, out, _ = run("roas_horizon.py", sample("roas_cohorts.csv"), "--as-of", "2026-11-16", "--net-share", "0.85", "--cpu-horizon", "90")
    check("roas_horizon cpu-horizon 90 divides by payers counted by day 90", code == 0 and "d180\tslow_payback\t78.93\tfull" in out and "affordable:\t80.39" in out and "payers counted by day 90" in out, out)
    code, out, _ = run("roas_horizon.py", sample("roas_cohorts.csv"), "--as-of", "2026-11-16", "--net-share", "0.85", "--payback-day", "30", "--cpu-horizon", "90")
    check("roas_horizon rejects a cpu-horizon later than the payback day", code == 2, out)
    long = temp_csv("campaign,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90,revenue_d180,revenue_d365\na,2025-10-01,1000,25,100,200,400,700,1100\n")
    code, out, _ = run("roas_horizon.py", long, "--as-of", "2026-11-16", "--net-share", "1", "--payback-day", "365", "--cpu-horizon", "30")
    check("roas_horizon accepts a 365 day payback", code == 0 and "roas_d365" in out and "a\t2025-10-01\t1000.00\t25\t0.10\t0.20\t0.40\t0.70\t1.10\td365\tpaid_back" in out, out)
    code, out, _ = run("count_check.py", sample("platform_counts.csv"))
    check(
        "count_check platform sample",
        code == 0
        and has_all(
            out,
            [
                "google_ads_android\t6900\t6400\tn/a\t1.08\tn/a\twithin_band\tno_store_count",
                "meta_ads_ios\t5200\t3000\tn/a\t1.73\tn/a\tplatform_over\tno_store_count",
                "all_android_installs\tn/a\t15900\t17100\tn/a\t0.93\tno_platform_count\twithin_band",
                "all_ios_installs\tn/a\t11200\t8600\tn/a\t1.30\tno_platform_count\tmmp_over",
                "band_rule:\t",
            ],
        ),
        out,
    )
    code, out, _ = run("count_check.py", sample("event_counts.csv"), "--events")
    check(
        "count_check events sample",
        code == 0
        and has_all(
            out,
            [
                "signup_completed\t5200\t5100\t1.02\twithin_band",
                "onboarding_complete\t3900\t5200\t0.75\tunder_counting",
                "purchase\t420\t300\t1.40\tover_counting",
                "purchase_restored\t12\t12\t1.00\tinsufficient_volume",
                "event_rule:\t",
            ],
        ),
        out,
    )
    bids = sample("bid_events.csv")
    code, out, _ = run("bid_event.py", bids, "--platform", "google", "--splits", "2", "--spend", "21000", "--affordable-cost", "110", "--daily-budget", "700")
    check(
        "bid_event google sample",
        code == 0
        and has_all(
            out,
            [
                "trial_started\t4\t1500\t1450\t34.5%\t24.2\tpick",
                "purchase\t5\t520\t500\t100.0%\t8.3\ttoo_thin",
                "trial_started\t14.00\t36.67\t14.00\t16.80\trange_ok",
                "budget_check:\t",
                "700.00 over 2 campaign(s) is 350.00 per campaign, against 168.00",
                "T29): ok",
            ],
        ),
        out,
    )
    code, out, _ = run("bid_event.py", bids, "--platform", "google", "--splits", "2", "--spend", "21000", "--affordable-cost", "110", "--daily-budget", "250")
    check("bid_event checks the budget per campaign, not the total", code == 0 and "250.00 over 2 campaign(s) is 125.00 per campaign, against 168.00" in out and "T29): too_small" in out, out)
    code, out, _ = run("bid_event.py", bids, "--platform", "meta", "--splits", "2", "--spend", "21000", "--affordable-cost", "110")
    check(
        "bid_event meta sample",
        code == 0
        and has_all(out, ["purchase\t5\t520\t500\t100.0%\t60.7\tpick", "purchase\t40.38\t105.77\t40.38\t48.46\trange_ok"]),
        out,
    )
    code, out, _ = run("bid_event.py", bids, "--platform", "meta", "--splits", "2", "--spend", "21000", "--affordable-cost", "110", "--daily-budget", "700")
    check("bid_event meta budget line carries the hypothesis tag", code == 0 and "budget_check:\t" in out and "hypothesis: T29 is Google guidance" in out, out)
    code, out, _ = run("skan_check.py", sample("skan_postbacks.csv"), "--purchase-from", "31")
    check(
        "skan_check sample",
        code == 0
        and has_all(
            out,
            [
                "meta_app_ios_prospecting\t3330\t41.4%\t49.5%\t9.0%\t72.7%\t3\t9.1%\tmostly_null",
                "google_app_ios_prospecting\t2230\t10.8%\t76.2%\t13.0%\t52.9%\t4\t17.6%\tok",
                "meta_app_ios_lookalike\t920\t6.5%\t93.5%\t0.0%\t93.0%\t2\t0.0%\tthin_schema",
                "meta_app_ios_retargeting\t15\t33.3%\t66.7%\t0.0%\t100.0%\t1\t0.0%\tinsufficient_volume",
                "skan_rule:\t",
            ],
        ),
        out,
    )
    code, out, _ = run("window_fit.py", sample("window_users.csv"), "--as-of", "2026-11-16", "--window-days", "1", "--window-days", "7", "--window-days", "30")
    check(
        "window_fit sample",
        code == 0
        and has_all(
            out,
            [
                "40\t40\t35.0%\t3\t12",
                "censoring:\t",
                "1\t57.5%\twindow_too_short",
                "7\t30.0%\twindow_too_short",
                "30\t5.0%\twindow_fits",
                "window_rule:\t",
            ],
        ),
        out,
    )
    code, out, _ = run("onboarding_steps.py", sample("onboarding_funnel.csv"))
    check(
        "onboarding_steps sample",
        code == 0
        and has_all(
            out,
            [
                "signup_completed_to_trial_started\t3600\t900\t25.0%\t3500\t700\t20.0%\t-20.0%\tworse",
                "trial_started_to_paid\t900\t360\t40.0%\t700\t280\t40.0%\t+0.0%\tstable",
                "whole_funnel\t10000\t360\t3.60%\t10400\t280\t2.69%\t-\t-",
                "bottleneck:\tsignup_completed_to_trial_started (-20.0% relative, T16)",
            ],
        ),
        out,
    )
    code, out, _ = run("fatigue.py", sample("fatigue_daily.csv"))
    check(
        "fatigue sample",
        code == 0
        and has_all(
            out,
            [
                "windows:\tprior 2026-11-03..2026-11-09\trecent 2026-11-10..2026-11-16",
                "video_pain_point_a\t10500\t10500\t1.20%\t0.80%\t1.30\t1.80\tfatigue_candidate",
                "carousel_features_b\t14000\t14000\t1.20%\t1.20%\t1.25\t1.27\tno_signal",
                "static_offer_c\t1400\t1400\t1.50%\t1.00%\t1.10\t1.30\tinsufficient_window",
            ],
        ),
        out,
    )


def pool_checks():
    small = sample("small_account.csv")
    a = "google_app_android_prospecting_a"
    b = "google_app_android_prospecting_b"
    c = "google_app_android_prospecting_c"
    pool = "google_app_android_prospecting=%s,%s,%s" % (a, b, c)
    code, out, _ = run("cpu.py", small, "--window-days", "90", "--pool", pool)
    check(
        "cpu pool and window",
        code == 0
        and has_all(
            out,
            [
                "google_app_android_prospecting\t2250.00\t1620\t21\t1.39\t107.14\t1.3%\tpooled",
                "meta_app_android_prospecting\t1200.00\t900\t9\t1.33\t133.33\t1.0%\tinsufficient_volume",
                "account\t3750.00\t2670\t33\t1.40\t113.64\t1.2%\tok",
                "window_rule:\tthe file covers 90 days",
                "pool:\tgoogle_app_android_prospecting = ",
            ],
        ),
        out,
    )
    code, out, _ = run("cpu.py", small, "--window-days", "90")
    check("cpu without a pool leaves campaigns thin", code == 0 and (a + "\t900.00\t640\t8") in out and "pooled" not in out, out)
    check("cpu pool across platforms rejected", run("cpu.py", small, "--pool", "x=%s,meta_app_android_prospecting" % a)[0] == 2)
    check("cpu pool across operating systems rejected", run("cpu.py", small, "--pool", "x=%s,google_app_ios_prospecting" % a)[0] == 2)
    check("cpu pool of retargeting with prospecting rejected", run("cpu.py", small, "--pool", "x=meta_app_android_prospecting,meta_app_android_retargeting")[0] == 2)
    check("cpu pool with an unknown member rejected", run("cpu.py", small, "--pool", "x=%s,google_app_android_prospecting_zzz" % a)[0] == 2)
    check("cpu pool of one member rejected", run("cpu.py", small, "--pool", "x=%s" % a)[0] == 2)
    check("cpu pool with a member in two pools rejected", run("cpu.py", small, "--pool", "x=%s,%s" % (a, b), "--pool", "y=%s,%s" % (b, c))[0] == 2)

    rows = "campaign,install_date,installs,paying_users\nmeta_app_android_a,2026-09-01,300,6\nmeta_app_android_b,2026-09-02,300,5\n"
    path = temp_csv(rows)
    base = ["--trial-days", "7", "--as-of", "2026-11-16"]
    code, out, _ = run("conversion_rate.py", path, *base, "--pool", "meta_app=meta_app_android_a,meta_app_android_b")
    check("conversion_rate pool label and line", code == 0 and "meta_app\t600\t600\t0\t11\t1.83%\tpooled" in out and "pool:\tmeta_app = meta_app_android_a, meta_app_android_b" in out, out)
    code, out, _ = run("conversion_rate.py", path, *base)
    check("conversion_rate without a pool is insufficient_volume", code == 0 and "insufficient_volume" in out and "pooled" not in out, out)
    check("conversion_rate pool of an unknown member rejected", run("conversion_rate.py", path, *base, "--pool", "m=meta_app_android_a,nope")[0] == 2)
    check("conversion_rate pool with no OS word in a member name rejected", run("conversion_rate.py", temp_csv("campaign,install_date,installs,paying_users\nmeta_app_a,2026-09-01,300,6\nmeta_app_b,2026-09-02,300,5\n"), *base, "--pool", "m=meta_app_a,meta_app_b")[0] == 2)
    code, out, _ = run("retention.py", temp_csv("campaign,install_date,installs,d7_retained\nmeta_app_android_a,2026-09-01,1000,150\nmeta_app_android_b,2026-09-02,1000,170\n"), "--as-of", "2026-11-16", "--pool", "meta_app=meta_app_android_a,meta_app_android_b")
    check("retention pool label", code == 0 and "meta_app\t2000\t2000\t0\t320\t16.0%\tpooled" in out, out)
    named = temp_csv("campaign,os,measurement,spend,installs,new_paying_users\nx_alpha,android,full,500,500,10\nx_beta,android,full,500,500,10\nx_gamma,ios,full,500,500,10\n")
    code, out, _ = run("cpu.py", named, "--pool", "x_pool=x_alpha,x_beta")
    check("cpu pool with no OS word reads the os column", code == 0 and "x_pool\t1000.00\t1000\t20\t" in out and "pooled" in out, out)
    check("cpu pool across the os column is rejected", run("cpu.py", named, "--pool", "x_pool=x_alpha,x_gamma")[0] == 2)
    check("cpu pool with no OS in names or column is rejected", run("cpu.py", temp_csv("campaign,spend,installs,new_paying_users\nx_alpha,500,500,10\nx_beta,500,500,10\n"), "--pool", "x_pool=x_alpha,x_beta")[0] == 2)


def reader_checks():
    path = temp_csv("Campaign;OS;Measurement;Spend;Installs;New Paying Users\ngoogle_app_android_a;android;full;1200;800;25\nmeta_app_android_b;android;full;500;300;10\n")
    code, out, _ = run("cpu.py", path)
    check(
        "cpu semicolon file and spaced headers",
        code == 0 and "google_app_android_a\t1200.00\t800\t25\t1.50\t48.00" in out and "account\t1700.00\t1100\t35\t1.55\t48.57" in out,
        out,
    )
    path = temp_csv("Campaign;OS;Measurement;Spend;Installs;New Paying Users\ngoogle_app_android_a;android;full;1.200,50;800;25\n")
    code, out, _ = run("cpu.py", path)
    check("cpu decimal comma turns on for a semicolon file", code == 0 and "google_app_android_a\t1200.50\t800\t25" in out, out)
    path = temp_csv("campaign,os,measurement,spend,installs,new_paying_users\ngoogle_app_android_a,android,full,\"1,200.50\",800,25\n")
    code, out, _ = run("cpu.py", path)
    check("cpu thousands separator", code == 0 and "google_app_android_a\t1200.50\t800\t25" in out, out)
    path = temp_csv("campaign,os,measurement,spend,installs,new_paying_users\ngoogle_app_android_a,android,full,\"1.200,50\",800,25\n")
    check("cpu decimal comma is rejected without the flag", run("cpu.py", path)[0] == 2)
    code, out, _ = run("cpu.py", path, "--decimal-comma")
    check("cpu decimal comma flag", code == 0 and "1200.50" in out, out)
    code, out, err = run("cpu.py", temp_csv("foo,bar\n1,2\n"))
    check("cpu error lists the headers found", code == 2 and "headers found" in err and "foo" in err, err)
    path = temp_csv("Campaign name,OS,Measurement,Cost (USD),Installs,New paying users\ngoogle_app_android_a,android,full,100,50,5\n")
    code, out, err = run("cpu.py", path)
    check(
        "header synonyms are mapped and reported on stderr",
        code == 0 and "header_mapping:\t" in err and "Campaign name -> campaign" in err and "Cost (USD) -> spend" in err and "header_mapping" not in out,
        err,
    )
    path = temp_csv("campaign,os,measurement,spend,installs,new_paying_users\na,android,full,,10,2\n")
    check("cpu blank spend exits 2", run("cpu.py", path)[0] == 2)
    path = temp_csv("source,platform_reported,mmp_count,store_count\na,abc,10,10\n")
    check("count_check non-numeric value exits 2", run("count_check.py", path)[0] == 2)
    for helper, name, plain, dotted, *extra in (
        ("count_check.py", "platform_counts.csv", "6900", "6.900"),
        ("cpu.py", "cpu_campaigns.csv", "6400", "6.400"),
        ("conversion_rate.py", "conversion_cohorts.csv", ",700,", ",1.700,", "--as-of", "2026-11-16", "--trial-days", "7"),
        ("retention.py", "retention_cohorts.csv", ",700,", ",1.700,", "--as-of", "2026-11-16"),
        ("roas_horizon.py", "roas_cohorts.csv", ",160,100,", ",1.160,100,", "--as-of", "2026-11-16", "--net-share", "0.85"),
        ("roas_horizon.py", "roas_cohorts.csv", ",160,100,", ",1160,1.100,", "--as-of", "2026-11-16", "--net-share", "0.85"),
        ("bid_event.py", "bid_events.csv", "14000,14000", "14.000,14000", "--platform", "google", "--splits", "2", "--spend", "21000", "--affordable-cost", "110", "--daily-budget", "700"),
        ("skan_check.py", "skan_postbacks.csv", ",1200", ",1.200", "--purchase-from", "31"),
        ("onboarding_steps.py", "onboarding_funnel.csv", "10400", "10.400"),
        ("fatigue.py", "fatigue_daily.csv", ",1500,", ",1.500,"),
    ):
        with open(sample(name), encoding="utf-8") as handle:
            path = temp_csv(handle.read().replace(plain, dotted, 1))
        code, out, err = run(helper, path, *extra)
        check(f"{helper} stops on a count with a dot between thousands", code == 2 and "remove the dot" in err, out + err)
    path = temp_csv("event,sdk_count,backend_count\npurchase,100,\n")
    code, out, err = run("count_check.py", path, "--events")
    check("count_check blank backend count is not guessed", code == 2 or "needs_data" in out + err, out + err)

    us = temp_csv("campaign,install_date,installs,paying_users\na,10/01/2026,100,3\n")
    base = ["--trial-days", "7", "--as-of", "2026-11-16"]
    check("conversion_rate US date needs the flag", run("conversion_rate.py", us, *base)[0] == 2)
    code, out, _ = run("conversion_rate.py", us, *base, "--us-dates")
    check("conversion_rate accepts US dates with the flag", code == 0 and "a\t100\t100\t0\t3\t3.00%" in out, out)
    us = temp_csv("campaign,install_date,installs,d7_retained\na,10/01/2026,100,15\n")
    check("retention US date needs the flag", run("retention.py", us, "--as-of", "2026-11-16")[0] == 2)
    code, out, _ = run("retention.py", us, "--as-of", "2026-11-16", "--us-dates")
    check("retention accepts US dates with the flag", code == 0 and "a\t100\t100\t0\t15\t15.0%" in out, out)
    us = temp_csv("install_date,paid_date\n" + "07/01/2026,07/05/2026\n" * 20)
    check("window_fit US date needs the flag", run("window_fit.py", us, "--as-of", "2026-11-16", "--window-days", "7")[0] == 2)
    code, out, _ = run("window_fit.py", us, "--as-of", "2026-11-16", "--window-days", "7", "--us-dates")
    check("window_fit accepts US dates with the flag", code == 0 and "20\t20\t0.0%\t4\t4" in out, out)
    head = "campaign,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90,revenue_d180\n"
    us = temp_csv(head + "a,05/15/2026,1000,25,200,400,800,1200\n")
    check("roas_horizon US date needs the flag", run("roas_horizon.py", us, "--as-of", "2026-11-16", "--net-share", "1")[0] == 2)
    code, out, _ = run("roas_horizon.py", us, "--as-of", "2026-11-16", "--net-share", "1", "--us-dates")
    check("roas_horizon accepts US dates with the flag", code == 0 and "a\t2026-05-15\t1000.00\t25\t0.20\t0.40\t0.80\t1.20\td180\tslow_payback" in out, out)
    comma = temp_csv(head.replace(",", ";") + "a;2026-05-15;1.000,00;25;200,00;400,00;800,00;1.200,00\n")
    code, out, _ = run("roas_horizon.py", comma, "--as-of", "2026-11-16", "--net-share", "1")
    check("roas_horizon decimal comma in a semicolon file", code == 0 and "a\t2026-05-15\t1000.00\t25\t0.20\t0.40\t0.80\t1.20" in out, out)
    check("roas_horizon needs a net share", run("roas_horizon.py", sample("roas_cohorts.csv"), "--as-of", "2026-11-16")[0] != 0)

    day = ["%02d" % d for d in range(3, 17)]
    rows = "date,ad,impressions,clicks,frequency\n" + "".join("11/%s/2026,x,5000,60,1.2\n" % d for d in day)
    us = temp_csv(rows)
    check("fatigue US date needs the flag", run("fatigue.py", us)[0] == 2)
    code, out, _ = run("fatigue.py", us, "--us-dates")
    check("fatigue accepts US dates with the flag", code == 0 and "windows:\tprior 2026-11-03..2026-11-09\trecent 2026-11-10..2026-11-16" in out and "x\t35000\t35000\t1.20%\t1.20%\t1.20\t1.20\tno_signal" in out, out)
    gap = temp_csv("date,ad,impressions,clicks,frequency\n2026-11-03,x,5000,60,1.2\n2026-11-16,x,5000,60,1.2\n")
    code, out, _ = run("fatigue.py", gap)
    check("fatigue with missing days is insufficient_window", code == 0 and "x\t-\t-\t-\t-\t-\t-\tinsufficient_window" in out, out)
    check("onboarding_steps with a missing column exits 2", run("onboarding_steps.py", temp_csv("stage,previous\ninstall,100\n"))[0] == 2)


def fix_checks():
    head = "campaign,os,measurement,spend,installs,new_paying_users\n"
    zero = temp_csv(head + "a_android,android,full,1000,500,25\na_ios,ios,full,1000,400,25\nb_android,android,full,0,100,5\n")
    code, out, _ = run("cpu.py", zero, "--window-days", "30")
    check(
        "cpu zero spend with paying users is unattributed and stays out of the OS table",
        code == 0 and "reclassified:\t" in out and "os_excluded:\t" in out and "android\t1000.00\t500\t25\t" in out and "b_android\t0.00" not in out,
        out,
    )
    low = temp_csv(head + "a_android,android,full,1000,500,25\na_ios,ios,full,1000,400,10\n")
    code, out, _ = run("cpu.py", low, "--window-days", "30")
    check("cpu prints no ratio when a side is under the floor", code == 0 and "os_ratio:\tn/a" in out and "not_compared" in out and "insufficient_volume" in out, out)
    one = temp_csv(head + "a_android,android,full,1000,500,25\n")
    code, out, _ = run("cpu.py", one, "--window-days", "30")
    check("cpu prints no ratio with one operating system", code == 0 and "os_ratio:\tn/a" in out and "not_compared" in out, out)
    dashed = temp_csv("campaign,os,measurement,spend,installs,new-paying-users\na_android,android,full,1000,500,25\n")
    code, out, _ = run("cpu.py", dashed)
    check("cpu reads a header written with dashes", code == 0 and "a_android\t1000.00\t500\t25" in out, out)
    alias = temp_csv("campaign,os,measurement,spend,installs,purchasers\na_android,android,full,1000,500,25\n")
    code, out, _ = run("cpu.py", alias)
    check("cpu reads purchasers as paying users", code == 0 and "a_android\t1000.00\t500\t25" in out, out)

    postbacks = temp_csv("campaign,window,conversion_value,postbacks\nc,1,10,100\nc,1,,5\n")
    code, out, _ = run("skan_check.py", postbacks, "--purchase-from", "31")
    line = [row for row in out.splitlines() if row.startswith("c\t")]
    check("skan_check one distinct fine value is thin_schema", code == 0 and bool(line) and line[0].endswith("\tthin_schema"), out)
    normal = temp_csv("campaign,window,conversion_value,postbacks\nc,1,0,900\nc,1,5,60\nc,1,20,30\nc,1,40,10\n")
    code, out, _ = run("skan_check.py", normal, "--purchase-from", "31")
    line = [row for row in out.splitlines() if row.startswith("c\t")]
    check("skan_check a high zero share with several non-zero values is ok, not thin_schema", code == 0 and bool(line) and line[0].endswith("\tok"), out)
    no_buy = temp_csv("campaign,window,conversion_value,postbacks\nc,1,0,900\nc,1,5,60\nc,1,20,30\n")
    code, out, _ = run("skan_check.py", no_buy, "--purchase-from", "31")
    line = [row for row in out.splitlines() if row.startswith("c\t")]
    check("skan_check no fine value at the purchase value is thin_schema", code == 0 and bool(line) and line[0].endswith("\tthin_schema"), out)

    roas = sample("roas_cohorts.csv")
    code, out, _ = run("roas_horizon.py", roas, "--as-of", "2026-11-16", "--net-share", "0.85", "--target-roas", "2", "--payback-day", "90")
    row = [r for r in out.splitlines() if r.startswith("google_app_ios_prospecting\t2026-05-15")]
    check("roas_horizon target ROAS moves the label", code == 0 and bool(row) and not row[0].endswith("paid_back"), out)
    code, out, _ = run("roas_horizon.py", roas, "--as-of", "2026-11-16", "--net-share", "0.85", "--payback-day", "45")
    check("roas_horizon rejects a payback day outside the horizons", code == 2, out)
    code, out, _ = run("roas_horizon.py", sample("account_cohorts.csv"), "--as-of", "2026-11-16", "--net-share", "0.85", "--cpu-horizon", "30")
    check("roas_horizon reads the account rows file for the all-spend payback line", code == 0 and "account_ios\t2026-05-15\t19000.00\t180\t0.22\t0.55\t0.84\t1.06\td180\tslow_payback" in out and "account_android\t2026-05-15\t21000.00\t220\t0.17\t0.43\t0.74\t0.94\tnot_yet\tnot_paid_back" in out and "account_rows:\tAn account_ row includes organic revenue" in out, out)
    split = "campaign,cohort_end,spend,paying_users,iap_revenue_d7,iap_revenue_d30,iap_revenue_d90,iap_revenue_d180,ad_revenue_d7,ad_revenue_d30,ad_revenue_d90,ad_revenue_d180\n"
    both = temp_csv(split + "a,2026-05-15,1000,25,200,400,800,1200,100,100,100,100\n")
    code, out, _ = run("roas_horizon.py", both, "--as-of", "2026-11-16", "--net-share", "0.5")
    check("roas_horizon applies the store fee to in-app purchases only", code == 0 and "a\t2026-05-15\t1000.00\t25\t0.20\t0.30\t0.50\t0.70" in out, out)
    mixed = temp_csv("campaign,cohort_end,spend,paying_users,revenue_d7,iap_revenue_d7\na,2026-05-15,1000,25,200,100\n")
    check("roas_horizon rejects revenue and iap revenue together", run("roas_horizon.py", mixed, "--as-of", "2026-11-16", "--net-share", "0.5")[0] == 2)

    cpu = sample("cpu_campaigns.csv")
    code, out, err = run("cpu.py", cpu, "--window-days", "30", "--compare", sample("cpu_previous.csv"), "--affordable-cost", "80.39", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16")
    check("cpu compare without --payer-day exits 2 and names the flag", code == 2 and "--compare needs --payer-day" in (out + err), out + err)
    code, out, _ = run("cpu.py", cpu, "--window-days", "30", "--compare", sample("cpu_previous.csv"), "--affordable-cost", "80.39", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-11-10", "--payer-day", "30")
    check("cpu maturity fails when the spend window ends too late", code == 0 and "maturity:\tneeds_data. Spend window ends 2026-11-10" in out and "over_affordable" not in out, out)
    code, out, _ = run("cpu.py", cpu, "--window-days", "30", "--trial-days", "7")
    check("cpu maturity flags must come together", code == 2, out)
    code, out, _ = run(
        "cpu.py", cpu, "--window-days", "30", "--compare", sample("cpu_previous.csv"),
        "--affordable-cost", "80.39", "--affordable-cost", "google_app_android_prospecting=95",
        "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30",
    )
    check(
        "cpu per-campaign affordable cost overrides the default",
        code == 0 and "google_app_android_prospecting\t+44.0%\t+32\t91.66\twithin_affordable" in out and "meta_app_android_prospecting\t+10.0%\t+4\tn/a\twithin_noise" in out,
        out,
    )
    code, out, _ = run(
        "cpu.py", cpu, "--window-days", "30", "--compare", sample("cpu_previous.csv"),
        "--affordable-cost", "google_app_android_prospecting=120",
        "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30",
    )
    check("cpu per-campaign ceiling above the cost reads within_affordable", code == 0 and "google_app_android_prospecting\t+44.0%\t+32\t91.66\twithin_affordable" in out and "meta_app_android_prospecting\t+10.0%\t+4\tn/a\twithin_noise" in out, out)
    code, out, _ = run("cpu.py", cpu, "--affordable-cost", "nope_campaign=90")
    check("cpu per-campaign ceiling for an unknown campaign exits 2", code == 2, out)
    organic = temp_csv(head + "a_android,android,full,1000,500,25\nOrganic,android,full,0,300,25\n,,,0,100,5\n")
    code, out, _ = run("cpu.py", organic, "--window-days", "30")
    check(
        "cpu organic paying users keep their label and stay out of T17",
        code == 0 and "organic\t0.00\t300\t25\tn/a\tn/a\t8.3%\torganic" in out and "unattributed\t0.00\t100\t5\t" in out and "T17:\t" not in out and "os_organic:\t25" in out and "reclassified:" not in out and "blended:\t" in out,
        out,
    )
    code, out, _ = run(
        "cpu.py", sample("cpu_campaigns.csv"), "--window-days", "30", "--compare", sample("cpu_previous.csv"),
        "--affordable-cost", "117.84", "--affordable-cost", "google_app_android_prospecting=110.50",
        "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30",
    )
    check("cpu payer-day 30 passes when the window ends 30 days before the export", code == 0 and "maturity:\tok." in out and "google_app_android_prospecting\t+44.0%\t+32\t91.66\twithin_affordable" in out and "meta_app_android_prospecting\t+10.0%\t+4\tn/a\twithin_noise" in out, out)
    code, out, _ = run(
        "cpu.py", sample("cpu_campaigns.csv"), "--window-days", "30", "--compare", sample("cpu_previous.csv"),
        "--affordable-cost", "117.84", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-11-02", "--payer-day", "30",
    )
    check("cpu payer-day 30 fails when the window ends only 14 days before the export", code == 0 and "maturity:\tneeds_data" in out and "within_affordable" not in out and "over_affordable" not in out, out)
    check("cpu payer-day needs the maturity flags", run("cpu.py", sample("cpu_campaigns.csv"), "--payer-day", "30")[0] == 2)
    mixed = temp_csv("campaign,spend,installs,new_paying_users\naccount_android,5000,2000,60\ngoogle_app_android_prospecting,3000,900,30\n")
    code, out, err = run("cpu.py", mixed, "--window-days", "30")
    check("cpu exits 2 when one file mixes account rows with campaign rows", code == 2 and "mixes account_ or all_paid rows" in (out + err), out + err)
    mixed_kinds = temp_csv("campaign,spend,installs,new_paying_users\naccount_ios,4000,1500,40\nall_paid,8000,3000,100\n")
    code, out, err = run("cpu.py", mixed_kinds, "--window-days", "30")
    check("cpu exits 2 when one file mixes account_ rows with all_paid rows", code == 2 and "mixes account_ or all_paid rows" in (out + err), out + err)
    first_hour = temp_csv("campaign,os,measurement,spend,installs,new_paying_users\naccount_ios,ios,full,6000,1500,30\naccount_android,android,full,4000,2500,50\n")
    code, out, err = run("cpu.py", first_hour, "--window-days", "30", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16")
    check("cpu runs on the first-hour account rows with the maturity flags and prints a blended account cost", code == 0 and "account_ios\t6000.00\t1500\t30\t" in out and "account_android\t4000.00\t2500\t50\t" in out and "account\t10000.00\t4000\t80\t" in out and "125.00" in out, out + err)
    check("cpu prints the account_rows line when account_ rows are present", "account_rows:\tAn account_ row includes organic paying users" in out, out)
    code, out, err = run("cpu.py", first_hour, "--window-days", "28", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu runs the documented first-hour command with --payer-day 30 and reads the window as mature", code == 0 and "maturity:\tok" in out and "125.00" in out, out + err)
    code, out, err = run("cpu.py", sample("cpu_campaigns.csv"), "--window-days", "30")
    check("cpu prints no account_rows line on campaign rows", code == 0 and "account_rows:" not in out, out)
    all_paid_only = temp_csv("campaign,spend,installs,new_paying_users\nall_paid,8400,3000,135\n")
    code, out, err = run("cpu.py", all_paid_only, "--window-days", "30")
    check("cpu prints the all_paid_rows caveat and no duplicate account line for a single all_paid row", code == 0 and "all_paid_rows:\tAn all_paid row built from RevenueCat or store counts includes organic" in out and "\naccount\t" not in "\n" + out, out + err)
    ios_named = temp_csv("campaign,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90\nc_ios,2026-05-15,1000,60,100,300,1200\nc_android,2026-05-15,1000,60,100,300,1200\n")
    code, out, err = run("roas_horizon.py", ios_named, "--as-of", "2026-11-16", "--net-share", "0.85")
    check("roas_horizon reads an ios-named row with no os column as unknown and an android-named row as not given", code == 0 and any(l.startswith("c_ios\t") and l.endswith("\tunknown") for l in out.splitlines()) and any(l.startswith("c_android\t") and l.endswith("\tnot_given") for l in out.splitlines()), out + err)
    check("roas_horizon ends the affordable line with a lower bound note when payers fall back to the export date", "A lower bound; add paying_users_d30 before using it as --affordable-cost" in out, out)
    retention_named = temp_csv("campaign,spend,installs,new_paying_users\nmeta_ios_d7retention,1000,500,25\nmeta_ios_prospecting,1000,500,25\n")
    code, out, err = run("cpu.py", retention_named, "--window-days", "90", "--pool", "meta_ios_pool=meta_ios_d7retention,meta_ios_prospecting")
    check("a new-user campaign named d7retention is not read as retargeting and can pool with prospecting", code == 0 and "meta_ios_pool\t" in out, out + err)
    platform_header = temp_csv("campaign,platform,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90\nc_a,iOS,2026-05-15,1000,60,100,300,1200\n")
    code, out, err = run("roas_horizon.py", platform_header, "--as-of", "2026-11-16", "--net-share", "0.85")
    check("a platform header maps to os and an iOS row with no measurement reads unknown", code == 0 and "platform -> os" in err and any(l.startswith("c_a\t") and l.endswith("\tunknown") for l in out.splitlines()), out + err)
    no_os = temp_csv("campaign,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90\nc_x,2026-05-15,1000,60,100,300,1200\n")
    code, out, err = run("roas_horizon.py", no_os, "--as-of", "2026-11-16", "--net-share", "0.85")
    check("roas_horizon reads a row with no os and no ios or android in its name as unknown", code == 0 and any(l.startswith("c_x\t") and l.endswith("\tunknown") for l in out.splitlines()), out + err)
    account_flags = ["--window-days", "28", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30"]
    with open(sample("account_cpu.csv"), encoding="utf-8") as handle:
        account_text = handle.read()
    piped = subprocess.run([sys.executable, os.path.join(HERE, "cpu.py"), "-", *account_flags], input=account_text, capture_output=True, text=True)
    code, direct, _ = run("cpu.py", sample("account_cpu.csv"), *account_flags)
    check("cpu reads the same rows from stdin as from the file path", piped.returncode == 0 and code == 0 and piped.stdout == direct and "125.00" in direct, piped.stdout + piped.stderr)
    stale_band = ["between one and two floors", "between 1 and 2 times the floor", "between 1 and 2 times that floor", "between 1 and 2 times it ", "between 1 and 2 times its floor", "25.1 to 50.2", "meta android meets a cut condition", "cut meta android by one step", "meta android cut review", "(cut condition under gate 4)"]
    pack_root = os.path.join(HERE, "..", "..")
    stale_hits = []
    for folder, _, names in os.walk(pack_root):
        for name in names:
            if name.endswith((".md", ".py")) and name != "selftest.py":
                with open(os.path.join(folder, name), encoding="utf-8") as handle:
                    text = handle.read().lower()
                stale_hits += [f"{name}: {phrase}" for phrase in stale_band if phrase in text]
    check("T26 band wording: no file puts weak_gain between one and two floors", not stale_hits, "; ".join(stale_hits))
    noisy = temp_csv(head + "a_android,android,full,1000,500,40\n")
    noisy_before = temp_csv(head + "a_android,android,full,800,450,36\n")
    code, out, _ = run("cpu.py", noisy, "--window-days", "30", "--compare", noisy_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare reads within_noise when the extra paying users are under the noise floor", code == 0 and "a_android\t+25.0%\t+4\tn/a\twithin_noise" in out and "within_affordable" not in out and "over_affordable" not in out, out)
    clear = temp_csv(head + "a_android,android,full,1000,500,40\n")
    clear_before = temp_csv(head + "a_android,android,full,500,300,20\n")
    code, out, _ = run("cpu.py", clear, "--window-days", "30", "--compare", clear_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare reads a cost once the extra paying users clear the noise floor", code == 0 and "a_android\t+100.0%\t+20\t25.00\twithin_affordable" in out, out)
    weak = temp_csv(head + "a_android,android,full,1000,500,50\n")
    weak_before = temp_csv(head + "a_android,android,full,800,450,40\n")
    code, out, _ = run("cpu.py", weak, "--window-days", "30", "--compare", weak_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare reads weak_gain between one and two times the noise floor and still prints the cost", code == 0 and "a_android\t+25.0%\t+10\t20.00\tweak_gain" in out and "within_affordable" not in out, out)
    paused = temp_csv(head + "a_android,android,full,500,300,30\n")
    paused_before = temp_csv(head + "a_android,android,full,1000,500,50\n")
    code, out, _ = run("cpu.py", paused, "--window-days", "30", "--compare", paused_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare accepts a spend decrease and reads the cost per paying user lost", code == 0 and "a_android\t-50.0%\t-20\t25.00\twithin_affordable" in out, out)
    paused_none = temp_csv(head + "a_android,android,full,500,300,50\n")
    code, out, _ = run("cpu.py", paused_none, "--window-days", "30", "--compare", paused_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare labels a spend decrease that lost no paying users no_paying_lost", code == 0 and "a_android\t-50.0%\t+0\tn/a\tno_paying_lost" in out, out)
    flat_now = temp_csv("campaign,spend,installs,new_paying_users\nall_paid,8400,3000,135\n")
    flat_before = temp_csv("campaign,spend,installs,new_paying_users\nall_paid,8000,2800,100\n")
    code, out, _ = run("cpu.py", flat_now, "--window-days", "30", "--compare", flat_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare on all_paid without the stepped spend reads the total change and stays needs_data", code == 0 and "all_paid\t+5.0%\t+35\t" in out and "all_paid\t+5.0%\t+35\tn/a\tneeds_data" in out, out)
    code, out, _ = run("cpu.py", flat_now, "--window-days", "30", "--compare", flat_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30", "--stepped-spend", "2000", "2400")
    check("cpu compare with the stepped spend judges the step on the stepped platform's own spend", code == 0 and "all_paid\t+20.0%\t+35\t11.43\twithin_affordable" in out and "\naccount\t+" not in out and "stepped_spend:\t" in out, out)
    code, out, _ = run("cpu.py", flat_now, "--window-days", "30", "--stepped-spend", "2000", "2400")
    check("cpu stepped-spend needs a compare file", code == 2, out)
    only_now = temp_csv(head + "a_android,android,full,1000,500,40\nb_android,android,full,500,200,20\n")
    only_before = temp_csv(head + "a_android,android,full,800,450,36\n")
    code, out, _ = run("cpu.py", only_now, "--window-days", "30", "--compare", only_before, "--affordable-cost", "100", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    check("cpu compare names a campaign that appears in one period only", code == 0 and "unmatched:\tb_android appear in one period only" in out, out)
    named = temp_csv(head + "a_android,android,full,1000,500,25\nRestricted,android,full,0,100,20\n(not set),android,full,0,100,5\nUNKNOWN,android,full,0,100,5\nNone,android,full,0,100,5\n")
    code, out, _ = run("cpu.py", named, "--window-days", "30")
    check("cpu reads restricted, unknown, none and (not set) in any case as unattributed", code == 0 and "unattributed\t0.00\t400\t35\t" in out and "restricted" not in out.lower().replace("unattributed", ""), out)
    split_os = temp_csv(head + "a_android,android,full,1000,500,25\nb_ios,ios,modelled,1000,500,25\n,ios,,0,100,10\n")
    code, out, _ = run("cpu.py", split_os, "--window-days", "30")
    check("cpu names the unattributed share per operating system", code == 0 and "os_excluded:\t10 paying users in unattributed rows are not in this table (T17). By os: ios 10." in out and "t17_os:\tandroid 0 of 25 paying users (0.0%); ios 10 of 35 paying users (28.6%, at or above T17)." in out, out)
    only_unknown = temp_csv(head + "a_android,android,full,1000,500,25\nb_ios,ios,,1000,500,25\n")
    code, out, _ = run("cpu.py", only_unknown, "--window-days", "30")
    check("cpu prints the measurement line only for modelled or skan_only rows", code == 0 and "measurement_unknown:\t" in out and "\nmeasurement:\t" not in out, out)
    skan_cost = temp_csv(head + "a_android,android,full,1000,500,25\nb_ios,ios,skan_only,1000,500,25\n")
    code, out, _ = run("cpu.py", skan_cost, "--window-days", "30")
    check("cpu warns when a cost row is labeled skan_only", code == 0 and "skan_only_cost_row:\t" in out, out)
    blank_cell = temp_csv("campaign,os,measurement,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90,revenue_d180\na,android,full,2026-05-15,1000,25,200,400,,\n")
    code, out, _ = run("roas_horizon.py", blank_cell, "--as-of", "2026-11-16", "--net-share", "0.7")
    check("roas_horizon reads a blank matured payback cell as needs_data, not open", code == 0 and "\tneeds_data\t" in out and "\topen\t" not in out, out)
    thin = temp_csv("campaign,os,measurement,cohort_end,spend,paying_users,paying_users_d30,revenue_d7,revenue_d30\na,android,full,2026-05-15,1000,40,12,200,400\n")
    code, out, _ = run("roas_horizon.py", thin, "--as-of", "2026-11-16", "--net-share", "0.7", "--payback-day", "30")
    check("roas_horizon prints n/a and a thin_payers line when day-N payers are under the T01 floor", code == 0 and "thin_payers:\ta 2026-05-15 (12)" in out and "\tn/a\tfull" in out, out)
    payer_rows = temp_csv("campaign,install_date,installs,paying_users\nmeta_app_android_a,2026-09-01,1000,20\nmeta_app_android_a,2026-10-25,1000,25\n")
    code, out, _ = run("conversion_rate.py", payer_rows, "--trial-days", "7", "--as-of", "2026-11-16", "--payer-day", "30")
    check("conversion_rate payer-day 30 drops cohorts younger than 30 days", code == 0 and "meta_app_android_a\t2000\t1000\t1000\t20\t2.00%" in out and "cohort age >= 30 days" in out, out)
    conv_org = temp_csv("campaign,install_date,installs,paying_users\nmeta_app_android_a,2026-09-01,1000,20\nmeta_app_android_b,2026-09-02,1000,22\norganic,2026-09-01,1000,80\n")
    code, out, _ = run("conversion_rate.py", conv_org, "--trial-days", "7", "--as-of", "2026-11-16")
    check(
        "conversion_rate gives organic its own row and keeps it out of the account rate",
        code == 0 and "organic\t1000\t1000\t0\t80\t8.00%\torganic" in out and "account\t2000\t2000\t0\t42\t2.10%\t-" in out and "weak_install_to_paid" not in out and "organic_rule:\t" in out,
        out,
    )
    ret_org = temp_csv("campaign,install_date,installs,d7_retained\nmeta_app_android_a,2026-09-01,1000,100\nmeta_app_android_b,2026-09-02,1000,110\norganic,2026-09-01,1000,400\n")
    code, out, _ = run("retention.py", ret_org, "--as-of", "2026-11-16")
    check(
        "retention gives organic its own row and keeps it out of the account figure",
        code == 0 and "organic\t1000\t1000\t0\t400\t40.0%\torganic" in out and "account\t2000\t2000\t0\t210\t10.5%\t-" in out and "weak_d7_retention" not in out and "organic_rule:\t" in out,
        out,
    )
    blank_ios = temp_csv(head + "a_android,android,full,1000,500,25\na_ios,ios,,1000,400,25\n")
    code, out, _ = run("cpu.py", blank_ios, "--window-days", "30")
    check("cpu blank measurement on an iOS row is unknown, not full", code == 0 and "\tunknown\t" in out and "measurement_unknown:\t" in out and "ios\t1000.00\t400\t25\t2.50\t40.00\t50.0%\t50.0%\tunknown" in out, out)
    head_roas = "campaign,cohort_end,spend,paying_users,paying_users_d90,revenue_d7,revenue_d30,revenue_d90,revenue_d180,os,measurement\n"
    skan = temp_csv(head_roas + "a_ios,2026-05-15,1000,60,50,200,400,800,1200,ios,skan_only\nb_android,2026-05-15,1000,60,50,200,400,800,1200,android,full\n")
    code, out, _ = run("roas_horizon.py", skan, "--as-of", "2026-11-16", "--net-share", "1", "--cpu-horizon", "90")
    check(
        "roas_horizon never judges payback for a skan_only cohort",
        code == 0 and "a_ios\t2026-05-15\t1000.00\t60\tskan_only\tskan_only\tskan_only\tskan_only\tn/a\tskan_only\tn/a\tskan_only" in out and "skan_only:\trevenue cells ignored" in out and "b_android\t2026-05-15\t1000.00\t60\t0.20\t0.40\t0.80\t1.20\td180\tslow_payback\t16.00\tfull" in out,
        out,
    )
    blank_roas = temp_csv(head_roas + "a_ios,2026-05-15,1000,60,50,200,400,800,1200,ios,\n")
    code, out, _ = run("roas_horizon.py", blank_roas, "--as-of", "2026-11-16", "--net-share", "1")
    check("roas_horizon blank measurement on an iOS row is unknown and out of the pool", code == 0 and "\tunknown" in out and "measurement:\tRows labeled modelled or unknown" in out and "affordable:\tn/a" in out, out)
    blank_day90 = temp_csv(head_roas + "c_ios,2026-05-15,1000,60,50,50,200,,5000,ios,full\n")
    code, out, _ = run("roas_horizon.py", blank_day90, "--as-of", "2026-11-16", "--net-share", "1")
    check("roas_horizon gives needs_data, not slow_payback, when the matured payback day is blank and a later day has a value", code == 0 and "\tneeds_data\t" in out and "\tslow_payback\t" not in out, out)
    no_payers = temp_csv("campaign,cohort_end,spend,paying_users,revenue_d7,revenue_d30,revenue_d90\nb_android,2026-05-15,1000,50,200,400,800\n")
    code, out, _ = run("roas_horizon.py", no_payers, "--as-of", "2026-11-16", "--net-share", "1")
    check("roas_horizon without paying_users_dN falls back to the export date count and says so", code == 0 and "payers counted to the export date for 1 cohorts" in out and "fallback:\tb_android 2026-05-15" in out, out)


def template_checks():
    skip = {"cpu_previous.csv", "small_account.csv", "account_cohorts.csv"}
    for name in sorted(os.listdir(DATA)):
        if name in skip or not name.endswith(".csv"):
            continue
        template = os.path.join(TEMPLATES, name)
        if not os.path.exists(template):
            check(f"template exists for {name}", False)
            continue
        with open(template, encoding="utf-8") as handle:
            blank = handle.readline().strip()
        with open(sample(name), encoding="utf-8") as handle:
            filled = handle.readline().strip()
        check(f"template header equals sample header for {name}", blank == filled, f"{blank} != {filled}")


EXAMPLES = {
    "cost-per-paying-user-app-ads": ("cpu.py", ["cpu_campaigns.csv", "--window-days", "30"]),
    "install-to-paid-by-campaign-app-ads": ("conversion_rate.py", ["conversion_cohorts.csv", "--as-of", "2026-11-16", "--trial-days", "7"]),
    "day-7-retention-by-campaign-app-ads": ("retention.py", ["retention_cohorts.csv", "--as-of", "2026-11-16"]),
    "cohort-roas-payback-app-ads": ("roas_horizon.py", ["roas_cohorts.csv", "--as-of", "2026-11-16", "--net-share", "0.85"]),
    "ad-platform-vs-store-count-check-app-ads": ("count_check.py", ["platform_counts.csv"]),
    "scale-or-hold-decision-app-ads": (
        "cpu.py",
        [
            "cpu_campaigns.csv", "--window-days", "30", "--compare", "cpu_previous.csv",
            "--affordable-cost", "117.84",
            "--affordable-cost", "google_app_android_prospecting=110.50",
            "--affordable-cost", "meta_app_android_prospecting=131.75",
            "--trial-days", "7", "--as-of", "2026-12-02", "--window-end", "2026-11-02", "--payer-day", "30",
        ],
    ),
    "in-app-event-audit-app-ads": ("count_check.py", ["event_counts.csv", "--events"]),
    "bid-event-picker-app-ads": ("bid_event.py", ["bid_events.csv", "--platform", "google", "--splits", "2", "--spend", "21000", "--affordable-cost", "110", "--daily-budget", "700"]),
    "meta-app-events-check-app-ads": ("count_check.py", ["event_counts.csv", "--events"]),
    "skadnetwork-conversion-value-check-app-ads": ("skan_check.py", ["skan_postbacks.csv", "--purchase-from", "31"]),
    "ios-vs-android-split-app-ads": ("cpu.py", ["cpu_campaigns.csv", "--window-days", "30"]),
    "attribution-window-fit-app-ads": ("window_fit.py", ["window_users.csv", "--as-of", "2026-11-16", "--window-days", "1", "--window-days", "7", "--window-days", "30"]),
    "onboarding-drop-off-finder-app-ads": ("onboarding_steps.py", ["onboarding_funnel.csv"]),
    "meta-creative-fatigue-check-app-ads": ("fatigue.py", ["fatigue_daily.csv"]),
}


def example_checks():
    for skill, (script, args) in EXAMPLES.items():
        resolved = [sample(a) if a.endswith(".csv") else a for a in args]
        code, out, _ = run(script, *resolved)
        produced = {" ".join(line.split()) for line in out.splitlines()}
        lines = [" ".join(line.split()) for line in example_block(skill) if line.strip()]
        missing = [line for line in lines if line not in produced]
        check(f"{skill} example block matches the {script} output", code == 0 and bool(lines) and not missing, str(missing))


def demo_block(heading):
    path = os.path.join(HERE, "..", "examples", "demo-outputs.md")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    section = text.split(heading, 1)[1]
    start = section.index("```text") + len("```text")
    return section[start:section.index("```", start)].splitlines()


def account_sample_checks():
    code, out, err = run("cpu.py", sample("account_cpu.csv"), "--window-days", "28", "--trial-days", "7", "--as-of", "2026-11-16", "--window-end", "2026-10-16", "--payer-day", "30")
    produced = {" ".join(line.split()) for line in out.splitlines()}
    lines = [" ".join(line.split()) for line in demo_block("## No Paid MMP: Account Rows") if line.strip()]
    missing = [line for line in lines if line not in produced]
    check("account_cpu.csv sample prints the account line and the account_rows caveat", code == 0 and "125.00" in out and "account_rows:" in out, out + err)
    check("demo-outputs account block matches the cpu.py output on account_cpu.csv", bool(lines) and not missing, str(missing))


def main():
    sample_checks()
    pool_checks()
    reader_checks()
    fix_checks()
    template_checks()
    example_checks()
    account_sample_checks()
    if FAILURES:
        print(f"FAIL: {len(FAILURES)} checks failed: " + ", ".join(FAILURES))
        return 1
    print("PASS: all helper self-tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
