-- Launch review, 3 Dec 2026 (lessons and FAQ against the product). The "Your own Claude" guide told a member whose
-- button was greyed out to "Build your robot first (step 4)". In Set up my robot, Build is step 5, and the extras
-- unlock only while GitHub is connected (step 1), because the connection is forgotten when the page closes.
-- Text only, one string, no schema change. Apply through the Supabase MCP, project vxnestmhtjotidhzzqbo.
update public.lesson_guides
   set data = replace(data::text,
         'Button greyed out? Build your robot first (step 4). The extras can only go into a copy that exists.',
         'Button greyed out? Press Connect GitHub in step 1 of Set up my robot: the connection is forgotten when you close the page. No copy yet? Build it in step 5 first; the extras can only go into a copy that exists.')::jsonb,
       updated_at = now()
 where id = 'qs-claude'
   and data::text like '%Build your robot first (step 4).%';
